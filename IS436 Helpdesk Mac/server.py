"""TCP helpdesk server with private sessions and a public chat room."""
import argparse
import logging
import socket
import socketserver
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path

from agent import run_console
from chatbot import respond
from database import Database
from protocol import encode_message, read_message, port_number
from tickets import FIELDS, PROMPTS, validate, ticket_number, format_ticket

HELP = '''Commands:
/help - Show commands
/faq - List FAQ topics (or type an IT question)
/agent - Request a live technician
/bot - Return to the chatbot or cancel an agent request
/ticket - Create a support ticket
/mytickets - List tickets from this chat session
/cancel - Cancel ticket creation
/room - Join the public chat room
/leave - Leave the public room
/rate 1-5 - Rate your support experience
exit - Disconnect gracefully'''


class Session:
    def __init__(self, server, sock):
        self.server = server
        self.sock = sock
        self.id = 'CHAT-' + uuid.uuid4().hex[:12].upper()
        self.mode = 'bot'
        self.fields = None
        self.feedback = False
        self.send_lock = threading.Lock()
        self.state_lock = threading.RLock()
        self.closed = False

    def send(self, sender, text, kind='message'):
        message = {'sender': sender, 'text': text, 'kind': kind, 'chat_id': self.id,
                   'time': datetime.now(timezone.utc).strftime('%H:%M:%S UTC')}
        try:
            with self.send_lock:
                if self.closed:
                    return False
                self.sock.sendall(encode_message(message))
            return True
        except OSError:
            self.close()
            return False

    def close(self):
        with self.send_lock:
            if not self.closed:
                self.closed = True
                try:
                    self.sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass


class HelpdeskServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, address, directory):
        self.database = Database(directory)
        self.sessions = {}
        self.lock = threading.RLock()
        self.stopping = threading.Event()
        log_dir = Path(directory).parent / 'logs'
        log_dir.mkdir(exist_ok=True)
        self.logger = logging.getLogger(f'helpdesk.{uuid.uuid4().hex}')
        self.logger.setLevel(logging.INFO)
        self.logger.propagate = False
        handler = logging.FileHandler(log_dir / 'chatlogs.txt', encoding='utf-8')
        handler.setFormatter(logging.Formatter('%(asctime)s %(message)s'))
        self.logger.addHandler(handler)
        super().__init__(address, ClientHandler)

    def log(self, session, sender, text):
        # Keep each log entry on one line and omit ticket form answers.
        self.logger.info('%s %s: %s', session.id, sender, text.replace('\r', ' ').replace('\n', ' '))

    def reply(self, session, sender, text):
        self.log(session, sender, text)
        return session.send(sender, text)

    def list_sessions(self, waiting_only=False):
        with self.lock:
            return [f'{s.id} | {s.mode}' for s in self.sessions.values() if not waiting_only or s.mode == 'waiting']

    def find_session(self, chat_id):
        with self.lock:
            return self.sessions.get(chat_id)

    def accept_agent(self, chat_id):
        s = self.find_session(chat_id)
        if not s:
            return False
        with s.state_lock:
            if s.mode != 'waiting' or s.fields is not None:
                return False
            s.mode = 'agent'
            return self.reply(s, 'Helpdesk', 'Live IT agent connected. Type /bot to return to automated support.')

    def is_agent_chat(self, chat_id):
        s = self.find_session(chat_id)
        if not s:
            return False
        with s.state_lock:
            return s.mode == 'agent' and not s.closed

    def end_agent(self, chat_id):
        s = self.find_session(chat_id)
        if not s:
            return False
        with s.state_lock:
            if s.mode != 'agent':
                return False
            s.mode = 'bot'
            return self.reply(s, 'Helpdesk', 'The agent ended the live chat. You are back with the chatbot.')

    def agent_reply(self, chat_id, text):
        s = self.find_session(chat_id)
        if not s:
            return False
        with s.state_lock:
            if s.mode != 'agent':
                return False
            return self.reply(s, 'IT Agent', text)

    def broadcast(self, sender, text):
        with self.lock:
            recipients = [s for s in self.sessions.values() if s.mode == 'room']
        self.log(sender, 'Public room', text)
        for recipient in recipients:
            recipient.send(sender.id, text)

    def stop(self):
        if self.stopping.is_set():
            return
        self.stopping.set()
        with self.lock:
            sessions = list(self.sessions.values())
        for session in sessions:
            session.send('Helpdesk', 'Server is shutting down. Goodbye.', 'exit')
            session.close()
        self.shutdown()

    def server_close(self):
        super().server_close()
        for handler in self.logger.handlers[:]:
            handler.close()
            self.logger.removeHandler(handler)


class ClientHandler(socketserver.BaseRequestHandler):
    def handle(self):
        server = self.server
        session = Session(server, self.request)
        with server.lock:
            if server.stopping.is_set():
                return
            server.sessions[session.id] = session
        print(f'{session.id} connected from {self.client_address[0]}.', flush=True)
        server.log(session, 'System', 'Connected')
        session.send('Helpdesk', f'Welcome to the IT Helpdesk! Your chat ID is {session.id}.\nType an IT question, /help for commands, or exit to disconnect. Please do not share passwords or sensitive data.')
        try:
            with self.request.makefile('rb') as reader:
                while not server.stopping.is_set():
                    message = read_message(reader)
                    if message is None:
                        break
                    text = message.get('text')
                    if not isinstance(text, str) or len(text) > 4000:
                        session.send('Helpdesk', 'Enter a text message of at most 4000 characters.')
                        continue
                    with session.state_lock:
                        if not self.process(session, text.strip()):
                            break
        except (OSError, ValueError) as error:
            server.log(session, 'System', f'Connection ended: {error}')
        finally:
            with server.lock:
                server.sessions.pop(session.id, None)
            session.close()
            server.log(session, 'System', 'Disconnected')
            print(f'{session.id} disconnected.', flush=True)

    def process(self, s, text):
        server = self.server
        command = text.casefold()
        if command in ('exit', '/exit', '/quit'):
            s.send('Helpdesk', 'Goodbye! Your chat has ended.', 'exit')
            return False
        if command == '/help':
            s.send('Helpdesk', HELP)
            return True
        if command == '/cancel':
            if s.fields is not None:
                s.fields = None
                s.send('Helpdesk', 'Ticket creation cancelled.')
            else:
                s.send('Helpdesk', 'There is no ticket form to cancel.')
            return True
        if command == '/bot':
            with server.lock:
                s.mode = 'bot'
                s.fields = None
                s.feedback = False
            s.send('Helpdesk', 'Automated support is active. Describe your issue.')
            return True
        if s.fields is not None:
            if command.startswith('/'):
                s.send('Helpdesk', 'Finish the ticket form or type /cancel first.')
                return True
            field = FIELDS[len(s.fields)]
            try:
                s.fields[field] = validate(field, text)
            except ValueError as error:
                s.send('Helpdesk', f'{error}\n{PROMPTS[field]}')
                return True
            if len(s.fields) < len(FIELDS):
                s.send('Helpdesk', PROMPTS[FIELDS[len(s.fields)]])
            else:
                fields = s.fields
                s.fields = None
                number = server.database.create_ticket(s.id, fields)
                server.reply(s, 'Helpdesk', f'Ticket {ticket_number(number)} created successfully. Status: Open | Priority: {fields["priority"]}.')
            return True
        if not text:
            return True
        if command == '/faq':
            s.send('Helpdesk', '\n'.join(row['question'] for row in server.database.faqs()))
        elif command == '/ticket':
            s.fields = {}
            s.send('Helpdesk', 'New support ticket. Type /cancel at any time.\n' + PROMPTS['name'])
        elif command == '/mytickets':
            rows = server.database.tickets(s.id)
            s.send('Helpdesk', '\n'.join(format_ticket(row) for row in rows) or 'No tickets created during this session.')
        elif command == '/agent':
            with server.lock:
                if s.mode == 'agent':
                    s.send('Helpdesk', 'You are already connected to an agent.')
                    return True
                s.mode = 'waiting'
                s.feedback = False
            s.send('Helpdesk', 'You are waiting for an IT agent. Type /bot to cancel, or /ticket to submit a ticket.')
            print(f'Live support requested by {s.id}. Use /accept {s.id}', flush=True)
        elif command == '/room':
            with server.lock:
                s.mode = 'room'
                s.feedback = False
            s.send('Helpdesk', 'Joined the PUBLIC chat room. Messages are visible to everyone in this room. Do not share private information. Type /leave to exit.')
        elif command == '/leave':
            with server.lock:
                if s.mode == 'room':
                    s.mode = 'bot'
            s.send('Helpdesk', 'Public room is not active. Type /help for options.')
        elif command.startswith('/rate'):
            parts = command.split()
            if len(parts) != 2 or parts[1] not in ('1', '2', '3', '4', '5'):
                s.send('Helpdesk', 'Use /rate followed by a number from 1 to 5.')
            else:
                server.database.add_feedback(s.id, int(parts[1]))
                s.send('Helpdesk', 'Thank you for your feedback!')
        elif command.startswith('/'):
            s.send('Helpdesk', 'Unknown command. Type /help.')
        elif s.mode == 'room':
            server.broadcast(s, text)
        elif s.mode in ('waiting', 'agent'):
            server.log(s, 'Client', text)
            print(f'{s.id} ({s.mode}): {text}', flush=True)
            if s.mode == 'waiting':
                s.send('Helpdesk', 'Your message was sent to the agent console. Please wait for acceptance.')
        else:
            server.log(s, 'Client', text)
            answer, s.feedback = respond(text, server.database, s.feedback)
            server.reply(s, 'Chatbot', answer)
        return True


def main():
    parser = argparse.ArgumentParser(description='Start the IT helpdesk server.')
    parser.add_argument('port', type=port_number)
    parser.add_argument('--host', default='127.0.0.1', help='Use 0.0.0.0 for a trusted local network.')
    parser.add_argument('--data', type=Path, default=Path(__file__).resolve().parent / 'data')
    args = parser.parse_args()
    try:
        with HelpdeskServer((args.host, args.port), args.data) as server:
            print(f'IT Helpdesk listening on {args.host}:{args.port}', flush=True)
            threading.Thread(target=run_console, args=(server,), daemon=True).start()
            try:
                server.serve_forever(poll_interval=0.2)
            except KeyboardInterrupt:
                # The main thread has already left serve_forever, so shutdown is unnecessary.
                server.stopping.set()
                with server.lock:
                    sessions = list(server.sessions.values())
                for session in sessions:
                    session.send('Helpdesk', 'Server is shutting down. Goodbye.', 'exit')
                    session.close()
    except OSError as error:
        parser.exit(1, f'Could not start server: {error}\n')


if __name__ == '__main__':
    main()
