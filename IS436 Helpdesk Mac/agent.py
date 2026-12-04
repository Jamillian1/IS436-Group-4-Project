"""Server console commands for the live helpdesk operator."""
import csv
from pathlib import Path
from database import STATUSES
from tickets import format_ticket

COMMANDS = '''Agent console commands:
/clients                      List connected clients
/queue                        List waiting clients
/accept CHAT-ID               Accept a live chat and select it
/select CHAT-ID               Select an accepted chat
/end [CHAT-ID]                Return the selected client to the chatbot
/tickets                      List all support tickets
/status ID STATUS [| notes]   Update a ticket (e.g. /status INC000001 In Progress)
/export                       Export tickets to a local CSV file
/help                         Show console commands
/shutdown                     Stop the server
Type a normal message to reply to the selected client.'''


def run_console(server):
    selected = None
    print(COMMANDS, flush=True)
    while not server.stopping.is_set():
        try:
            text = input().strip()
        except (EOFError, KeyboardInterrupt):
            return
        if not text:
            continue
        command, _, arg = text.partition(' ')
        arg = arg.strip()
        try:
            if command == '/shutdown':
                server.stop()
                return
            if command == '/help':
                print(COMMANDS, flush=True)
            elif command in ('/clients', '/queue'):
                rows = server.list_sessions(waiting_only=command == '/queue')
                print('\n'.join(rows) or 'No clients found.', flush=True)
            elif command == '/accept':
                if server.accept_agent(arg.upper()):
                    selected = arg.upper()
                    print(f'Now chatting with {selected}.', flush=True)
                else:
                    print('No waiting client with that ID.', flush=True)
            elif command == '/select':
                if server.is_agent_chat(arg.upper()):
                    selected = arg.upper()
                    print(f'Now chatting with {selected}.', flush=True)
                else:
                    print('That client is not in an active agent chat.', flush=True)
            elif command == '/end':
                target = arg.upper() or selected
                print('Chat ended.' if server.end_agent(target) else 'No active chat.', flush=True)
                if target == selected:
                    selected = None
            elif command == '/tickets':
                rows = server.database.tickets()
                print('\n'.join(format_ticket(row) for row in rows) or 'No tickets yet.', flush=True)
            elif command == '/status':
                number, _, rest = arg.partition(' ')
                status, _, notes = rest.partition('|')
                status = next((s for s in STATUSES if s.casefold() == status.strip().casefold()), None)
                if status is None:
                    raise ValueError('Status must be Open, In Progress, Resolved or Closed.')
                number = int(number.upper().removeprefix('INC'))
                print('Ticket updated.' if server.database.update_ticket(number, status, notes.strip()) else 'Ticket not found.', flush=True)
            elif command == '/export':
                rows = server.database.tickets()
                path = Path(server.database.directory).parent / 'reports' / 'tickets.csv'
                path.parent.mkdir(exist_ok=True)
                with path.open('w', encoding='utf-8', newline='') as file:
                    fields = list(rows[0]) if rows else ['id', 'chat_id', 'name', 'email', 'category', 'description', 'priority', 'status', 'created_at', 'updated_at', 'resolution']
                    writer = csv.DictWriter(file, fieldnames=fields)
                    writer.writeheader()
                    # Escape spreadsheet formula prefixes in user-entered text.
                    writer.writerows({k: "'"+v if isinstance(v, str) and v.startswith(('=', '+', '-', '@', '\t', '\r', '\n')) else v for k,v in row.items()} for row in rows)
                print(f'Exported to {path}', flush=True)
            elif command.startswith('/'):
                print('Unknown command. Type /help.', flush=True)
            elif not server.agent_reply(selected, text):
                print('Select an active client using /accept or /select first.', flush=True)
        except (ValueError, OSError) as error:
            print(f'Error: {error}', flush=True)
