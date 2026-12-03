
import unittest
import tempfile
from pathlib import Path
import tickets


class TestTickets(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_file = tickets.TICKET_FILE
        tickets.TICKET_FILE = (
            Path(self.temp_dir.name) / "tickets.json"
        )

    def tearDown(self):
        tickets.TICKET_FILE = self.original_file
        self.temp_dir.cleanup()

    def test_create_ticket(self):
        ticket = tickets.create_ticket(
            "My laptop keeps freezing."
        )

        self.assertEqual(ticket["id"], 1)
        self.assertEqual(ticket["status"], "Open")
        self.assertEqual(
            ticket["description"],
            "My laptop keeps freezing."
        )
        self.assertIn("timestamp", ticket)

    def test_unique_ids(self):
        first = tickets.create_ticket("Laptop issue")
        second = tickets.create_ticket("Monitor issue")

        self.assertNotEqual(first["id"], second["id"])

    def test_persistence(self):
        ticket = tickets.create_ticket("Printer issue")
        stored = tickets.load_tickets()

        self.assertIn(ticket, stored)

    def test_get_ticket(self):
        ticket = tickets.create_ticket("Software issue")
        result = tickets.get_ticket(ticket["id"])

        self.assertEqual(ticket, result)

    def test_missing_ticket(self):
        self.assertIsNone(tickets.get_ticket(999))

    def test_update_status(self):
        ticket = tickets.create_ticket("Network issue")

        tickets.update_ticket_status(
            ticket["id"], "Resolved"
        )

        updated = tickets.get_ticket(ticket["id"])
        self.assertEqual(updated["status"], "Resolved")

    def test_empty_description(self):
        with self.assertRaises(ValueError):
            tickets.create_ticket("")

    def test_invalid_status(self):
        ticket = tickets.create_ticket("Computer issue")

        with self.assertRaises(ValueError):
            tickets.update_ticket_status(
                ticket["id"], "Invalid"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)

