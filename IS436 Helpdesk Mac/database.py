"""SQLite storage for FAQs, tickets and feedback."""
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from faq import FAQS

CATEGORIES = ('Hardware', 'Software', 'Network', 'Account Access', 'Security', 'Other')
PRIORITIES = ('Low', 'Medium', 'High', 'Critical')
STATUSES = ('Open', 'In Progress', 'Resolved', 'Closed')


def timestamp():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


class Database:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        self.faq_path = self.directory / 'faq.db'
        self.ticket_path = self.directory / 'tickets.db'
        self.initialize()

    @contextmanager
    def connect(self, path):
        # Each thread uses its own connection to avoid sharing SQLite connections.
        conn = sqlite3.connect(path, timeout=10)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def initialize(self):
        with self.connect(self.faq_path) as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS faq (
                id INTEGER PRIMARY KEY, topic TEXT UNIQUE NOT NULL,
                keywords TEXT NOT NULL, question TEXT NOT NULL, answer TEXT NOT NULL)''')
            conn.executemany('INSERT OR IGNORE INTO faq(topic, keywords, question, answer) VALUES (?, ?, ?, ?)', FAQS)
        with self.connect(self.ticket_path) as conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT NOT NULL,
                name TEXT NOT NULL, email TEXT NOT NULL, category TEXT NOT NULL,
                description TEXT NOT NULL, priority TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Open', created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL, resolution TEXT NOT NULL DEFAULT '')''')
            conn.execute('''CREATE TABLE IF NOT EXISTS feedback (
                id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT NOT NULL,
                rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5), created_at TEXT NOT NULL)''')

    def faqs(self):
        with self.connect(self.faq_path) as conn:
            return [dict(row) for row in conn.execute('SELECT * FROM faq ORDER BY id')]

    def create_ticket(self, chat_id, fields):
        now = timestamp()
        with self.connect(self.ticket_path) as conn:
            cursor = conn.execute('''INSERT INTO tickets
                (chat_id, name, email, category, description, priority, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (chat_id, fields['name'], fields['email'], fields['category'],
                 fields['description'], fields['priority'], now, now))
            return cursor.lastrowid

    def tickets(self, chat_id=None):
        with self.connect(self.ticket_path) as conn:
            if chat_id is None:
                rows = conn.execute('SELECT * FROM tickets ORDER BY id DESC')
            else:
                rows = conn.execute('SELECT * FROM tickets WHERE chat_id = ? ORDER BY id DESC', (chat_id,))
            return [dict(row) for row in rows]

    def update_ticket(self, number, status, resolution=''):
        if status not in STATUSES:
            raise ValueError('Invalid ticket status.')
        with self.connect(self.ticket_path) as conn:
            result = conn.execute('UPDATE tickets SET status=?, resolution=CASE WHEN ? = \'\' THEN resolution ELSE ? END, updated_at=? WHERE id=?',
                                  (status, resolution, resolution, timestamp(), number))
            return result.rowcount == 1

    def add_feedback(self, chat_id, rating):
        with self.connect(self.ticket_path) as conn:
            conn.execute('INSERT INTO feedback(chat_id, rating, created_at) VALUES (?, ?, ?)', (chat_id, rating, timestamp()))
