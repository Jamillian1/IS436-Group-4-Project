import argparse
import json
import socket
import tempfile
import threading
import unittest
from pathlib import Path
from database import Database
from chatbot import respond
from protocol import encode_message, read_message, port_number
from server import HelpdeskServer
from tickets import validate


class DatabaseTests(unittest.TestCase):
    def test_database_and_matching(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Database(Path(tmp) / 'data')
            self.assertEqual(len(db.faqs()), 20)
            self.assertIn('password reset portal', respond('forgot my password', db)[0])
            self.assertIn('password reset portal', respond('passwrod', db)[0])
            self.assertIn('/agent', respond('no', db, True)[0])
            self.assertIn('could not find', respond('zebra', db)[0])
            fields = dict(name='Demo User', email='demo@example.com', category='Network', description="VPN isn't connecting", priority='High')
            number = db.create_ticket('CHAT-TEST', fields)
            self.assertTrue(db.update_ticket(number, 'Resolved', 'Fixed VPN'))
            reopened = Database(Path(tmp) / 'data')
            self.assertEqual(reopened.tickets('CHAT-TEST')[0]['resolution'], 'Fixed VPN')
            self.assertEqual(reopened.tickets('CHAT-OTHER'), [])
            self.assertEqual(len(reopened.faqs()), 20)

    def test_validation(self):
        for bad in ('abc', '1024', '65536'):
            with self.assertRaises(argparse.ArgumentTypeError):
                port_number(bad)
        self.assertEqual(port_number('1025'), 1025)
        self.assertEqual(port_number('65535'), 65535)
        with self.assertRaises(ValueError):
            validate('email', 'not-an-email')
        self.assertEqual(validate('category', '3'), 'Network')
        self.assertEqual(validate('priority', 'high'), 'High')


class NetworkTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = HelpdeskServer(('127.0.0.1', 0), Path(self.tmp.name) / 'data')
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={'poll_interval': 0.05})
        self.thread.start()
        self.clients = []

    def tearDown(self):
        self.server.stop()
        for sock, reader in self.clients:
            reader.close()
            sock.close()
        self.thread.join(3)
        self.server.server_close()
        self.tmp.cleanup()

    def connect(self):
        sock = socket.create_connection(self.server.server_address, timeout=3)
        reader = sock.makefile('rb')
        self.clients.append((sock, reader))
        welcome = read_message(reader)
        self.assertIn('Welcome', welcome['text'])
        self.assertIn('exit', welcome['text'])
        self.assertTrue(welcome['time'].endswith('UTC'))
        return sock, reader, welcome['chat_id']

    def send(self, client, text):
        client[0].sendall(encode_message({'text': text}))

    def get(self, client):
        return read_message(client[1])

    def exchange(self, client, text):
        self.send(client, text)
        return self.get(client)['text']

    def test_bot_ticket_and_persistence(self):
        a = self.connect()
        self.assertIn('VPN client', self.exchange(a, 'vpn'))
        self.assertIn('/agent', self.exchange(a, 'no'))
        self.assertIn('name', self.exchange(a, '/ticket'))
        self.assertIn('email', self.exchange(a, 'Demo User'))
        self.assertIn('valid email', self.exchange(a, 'wrong'))
        self.assertIn('category', self.exchange(a, 'demo@example.com'))
        self.assertIn('Describe', self.exchange(a, '3'))
        self.assertIn('priority', self.exchange(a, 'VPN will not connect'))
        self.assertIn('INC000001', self.exchange(a, '3'))
        self.assertIn('High', self.exchange(a, '/mytickets'))
        self.assertTrue(self.server.database.update_ticket(1, 'Resolved'))
        self.assertIn('Resolved', self.exchange(a, '/mytickets'))
        b = self.connect()
        self.assertIn('No tickets', self.exchange(b, '/mytickets'))
        self.assertIn('Thank you', self.exchange(a, '/rate 5'))
        self.send(a, 'exit')
        self.assertEqual(self.get(a)['kind'], 'exit')
        self.assertIsNone(self.get(a))
        with self.server.database.connect(self.server.database.ticket_path) as db:
            self.assertEqual(db.execute('SELECT rating FROM feedback').fetchone()[0], 5)
        self.assertIn('VPN client', (Path(self.tmp.name) / 'logs/chatlogs.txt').read_text())
        self.assertNotIn('demo@example.com', (Path(self.tmp.name) / 'logs/chatlogs.txt').read_text())

    def test_agent_and_public_room(self):
        a, b, c = self.connect(), self.connect(), self.connect()
        self.assertEqual(len({a[2], b[2], c[2]}), 3)
        self.assertIn('waiting', self.exchange(a, '/agent'))
        self.assertTrue(self.server.accept_agent(a[2]))
        self.assertIn('connected', self.get(a)['text'])
        self.send(a, 'My computer is slow')
        self.assertTrue(self.server.agent_reply(a[2], 'Try restarting.'))
        self.assertEqual(self.get(a)['sender'], 'IT Agent')
        self.assertTrue(self.server.end_agent(a[2]))
        self.assertIn('chatbot', self.get(a)['text'])
        self.assertIn('PUBLIC', self.exchange(a, '/room'))
        self.assertIn('PUBLIC', self.exchange(b, '/room'))
        self.send(a, 'Public demo message')
        self.assertEqual(self.get(a)['text'], 'Public demo message')
        self.assertEqual(self.get(b)['text'], 'Public demo message')
        self.assertIn('password reset portal', self.exchange(c, 'password'))
        self.exchange(b, '/leave')
        self.assertIn('password reset portal', self.exchange(b, 'password'))

    def test_shutdown(self):
        a = self.connect()
        self.server.stop()
        self.assertEqual(self.get(a)['kind'], 'exit')
        self.assertIsNone(self.get(a))

    def test_cancel_and_framing(self):
        a = self.connect()
        self.exchange(a, '/ticket')
        self.assertIn('cancelled', self.exchange(a, '/cancel'))
        # Multiple messages in one TCP write must still be handled separately.
        a[0].sendall(encode_message({'text':'hi'}) + encode_message({'text':'password'}))
        self.assertIn('Hello', self.get(a)['text'])
        self.assertIn('password reset', self.get(a)['text'])


if __name__ == '__main__':
    unittest.main()
