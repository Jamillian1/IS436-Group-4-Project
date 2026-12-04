import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

#This makes it so the server and the ticket manager use the same file
TICKET_FILE = Path('tickets.json')
STATUSES = ('Open', 'In Progress', 'Resolved', 'Closed')


def load_tickets():
  #Reads the saved tickets, or return an empty directory if they don't exist
  if not TICKET_FILE.exists():
    return {}
    with TICKET_FILE.open('r', encoding='utf-8) as file:
                          tickets = json.load(file)
    if not isinstance(tickets, dict):
      raise ValueError('The ticket file must contain a dictionary.')
      for ticket_id, ticket in ticket.items():
        if (not isinstance(ticket, dict) or ticket.get('id') != ticket_id
            or not all (isinstance(ticket.get(field), str)
                        for field in ('description, 'timestamp', 'status'))):
                                      raise ValueError(f'Invalid ticket record: {ticket_id}')
                                      return tickets


  def save_tickets(tickets):
     # Write to a temporary file first so a failed write does not erase the database.
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8',
                                         dir=TICKET_FILE.parent, delete=False) as file:
            temp_path = Path(file.name)
            json.dump(tickets, file, indent=2)
        os.replace(temp_path, TICKET_FILE)
    finally:
        if temp_path is not None and temp_path.exists():
            temp_path.unlink()


def initialize_database():
    if not TICKET_FILE.exists():
        save_tickets({})
    else:
        load_tickets()


def create_ticket(description):
    # Keep the same ticket ID and fields as the helpdesk server.
    description = description.strip()
    if not description:
        raise ValueError('The ticket description cannot be empty.')
    tickets = load_tickets()
    expected_ids = {f'T{number}' for number in range(1001, 1001 + len(tickets))}
    # The server uses the number of records to generate its next ID.
    if set(tickets) != expected_ids:
        raise ValueError('Ticket IDs are not sequential. Check the database before adding tickets.')
    ticket_id = 'T' + str(1001 + len(tickets))
    tickets[ticket_id] = {
        'id': ticket_id,
        'description': description,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'status': 'Open'
    }
    save_tickets(tickets)
    return ticket_id


def get_ticket(ticket_id):
    # Accept lowercase ticket IDs as well as uppercase IDs.
    return load_tickets().get(ticket_id.strip().upper())


def list_tickets():
    return list(load_tickets().values())


def update_ticket_status(ticket_id, status):
    ticket_id = ticket_id.strip().upper()
    status = next((option for option in STATUSES
                   if option.lower() == status.strip().lower()), None)
    if status is None:
        raise ValueError('Choose Open, In Progress, Resolved, or Closed.')
    tickets = load_tickets()
    if ticket_id not in tickets:
        return False
    # Only change the status and keep the original ticket information.
    tickets[ticket_id]['status'] = status
    save_tickets(tickets)
    return True


def display_ticket(ticket):
    print(f"Ticket {ticket['id']} | {ticket['description']} | "
          f"Created: {ticket['timestamp']} | Status: {ticket['status']}")


def main():
    print('===== IT Helpdesk Ticket Database =====')
    print('Run from the same folder as proj_server.py.')
    print('Stop the server before creating tickets or changing statuses here.')
    try:
        initialize_database()
    except (OSError, ValueError) as error:
        print(f'Could not open the ticket database: {error}')
        return
    while True:
        print('\n1. Create a ticket')
        print('2. View all tickets')
        print('3. Search for a ticket')
        print('4. Update ticket status')
        print('5. Exit')
        try:
            choice = input('Select an option: ').strip()
            if choice == '1':
                description = input('Describe the IT issue: ')
                ticket_id = create_ticket(description)
                print(f'Ticket {ticket_id} was created successfully.')
            elif choice == '2':
                tickets = list_tickets()
                if not tickets:
                    print('No tickets found.')
                for ticket in tickets:
                    display_ticket(ticket)
            elif choice == '3':
                ticket = get_ticket(input('Enter the ticket ID: '))
                if ticket:
                    display_ticket(ticket)
                else:
                    print('Ticket not found.')
            elif choice == '4':
                ticket_id = input('Enter the ticket ID: ')
                for number, status in enumerate(STATUSES, 1):
                    print(f'{number}. {status}')
                selection = input('Select a status: ').strip()
                if selection not in ('1', '2', '3', '4'):
                    print('Invalid status selection.')
                    continue
                if update_ticket_status(ticket_id, STATUSES[int(selection) - 1]):
                    print('Ticket status updated.')
                else:
                    print('Ticket not found.')
            elif choice == '5':
                print('Ticket database closed.')
                break
            else:
                print('Please choose an option from 1 to 5.')
        except (OSError, ValueError) as error:
            print(f'Error: {error}')
        except (EOFError, KeyboardInterrupt):
            print('\nTicket database closed.')
            break


if __name__ == '__main__':
    main()

