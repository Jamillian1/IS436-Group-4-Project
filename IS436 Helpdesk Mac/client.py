"""Command-line client and shared connection class."""
import argparse
import socket
import threading
from protocol import encode_message, read_message, port_number, display_message


class Connection:
    def __init__(self, host, port):
        self.socket = socket.create_connection((host, port), timeout=5)
        self.socket.settimeout(None)
        self.reader = self.socket.makefile('rb')
        self.closed = threading.Event()
        self.lock = threading.Lock()

    def send(self, text):
        with self.lock:
            if self.closed.is_set():
                raise OSError('Connection is closed.')
            self.socket.sendall(encode_message({'text': text}))

    def receive(self):
        return read_message(self.reader)

    def close(self):
        with self.lock:
            if self.closed.is_set():
                return
            self.closed.set()
            try:
                self.socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            self.socket.close()
        self.reader.close()


def main():
    parser = argparse.ArgumentParser(description='Connect to the IT helpdesk.')
    parser.add_argument('port', type=port_number)
    parser.add_argument('--host', default='127.0.0.1')
    args = parser.parse_args()
    try:
        connection = Connection(args.host, args.port)
    except OSError as error:
        parser.exit(1, f'Could not connect to the helpdesk: {error}\n')

    def send_input():
        while not connection.closed.is_set():
            try:
                text = input()
            except (EOFError, KeyboardInterrupt):
                text = 'exit'
            try:
                connection.send(text)
            except OSError:
                break
            if text.strip().casefold() in ('exit', '/exit', '/quit'):
                break

    try:
        # The main thread receives messages, allowing it to exit on server shutdown.
        welcome = connection.receive()
        if welcome is None:
            print('Server closed the connection.')
            return
        print(display_message(welcome), flush=True)
        threading.Thread(target=send_input, daemon=True).start()
        while True:
            message = connection.receive()
            if message is None:
                print('Server disconnected.', flush=True)
                break
            print(display_message(message), flush=True)
            if message.get('kind') == 'exit':
                break
    except KeyboardInterrupt:
        try:
            connection.send('exit')
        except OSError:
            pass
    except (OSError, ValueError) as error:
        print(f'Connection ended: {error}')
    finally:
        connection.close()


if __name__ == '__main__':
    main()
