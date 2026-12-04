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
    
