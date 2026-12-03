
import json
from datetime import datetime
from pathlib import Path
from threading import Lock

TICKET_FILE = Path(__file__).parent / "tickets.json"
ticket_lock = Lock()


# Load existing tickets from the database
def load_tickets():
    try:
        with open(TICKET_FILE, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []


# Generate a unique ticket ID
def generate_ticket_id(tickets):
    if not tickets:
        return 1

    return max(ticket["id"] for ticket in tickets) + 1


# Save tickets to the database
def save_tickets(tickets):
    with open(TICKET_FILE, "w") as file:
        json.dump(tickets, file, indent=4)


# Create a new support ticket
def create_ticket(description):
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Ticket description cannot be empty.")

    with ticket_lock:
        tickets = load_tickets()

        ticket = {
            "id": generate_ticket_id(tickets),
            "description": description.strip(),
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "status": "Open"
        }

        tickets.append(ticket)
        save_tickets(tickets)

    return ticket


# Retrieve a ticket using its ID
def get_ticket(ticket_id):
    with ticket_lock:
        tickets = load_tickets()

        for ticket in tickets:
            if ticket["id"] == ticket_id:
                return ticket

    return None


# Update an existing ticket's status
def update_ticket_status(ticket_id, status):
    valid_statuses = ["Open", "In Progress", "Resolved"]

    if status not in valid_statuses:
        raise ValueError("Invalid ticket status.")

    with ticket_lock:
        tickets = load_tickets()

        for ticket in tickets:
            if ticket["id"] == ticket_id:
                ticket["status"] = status
                save_tickets(tickets)
                return ticket

    return None

