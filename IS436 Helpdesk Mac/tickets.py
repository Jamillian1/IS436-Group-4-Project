"""Ticket form validation and formatting."""
import re
from database import CATEGORIES, PRIORITIES

FIELDS = ('name', 'email', 'category', 'description', 'priority')
PROMPTS = {
    'name': 'Enter your name:',
    'email': 'Enter your email address:',
    'category': 'Choose a category: ' + ' | '.join(f'{i}. {v}' for i, v in enumerate(CATEGORIES, 1)),
    'description': 'Describe the issue (do not include passwords or other secrets):',
    'priority': 'Choose a priority: ' + ' | '.join(f'{i}. {v}' for i, v in enumerate(PRIORITIES, 1)),
}


def validate(field, value):
    value = value.strip()
    if not value:
        raise ValueError('This field cannot be blank.')
    if field == 'email' and (len(value) > 254 or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', value)):
        raise ValueError('Enter a valid email address.')
    if field in ('category', 'priority'):
        options = CATEGORIES if field == 'category' else PRIORITIES
        if value.isascii() and value.isdigit() and len(value) <= 2 and 1 <= int(value) <= len(options):
            return options[int(value)-1]
        for option in options:
            if option.casefold() == value.casefold():
                return option
        raise ValueError('Choose one of the listed options.')
    if len(value) > (2000 if field == 'description' else 254 if field == 'email' else 100):
        raise ValueError('Your response is too long.')
    return value


def ticket_number(number):
    return f'INC{number:06d}'


def format_ticket(row):
    return f"{ticket_number(row['id'])} | {row['category']} | {row['priority']} | {row['status']} | {row['description']}"
