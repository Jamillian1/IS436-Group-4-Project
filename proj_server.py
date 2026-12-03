import sys

def main():
  port = port_number()
  print(f"This Port {PORT} is valid, server will listen.")



def port_number():
  #checks command-line arguments and port is an integer and in range
  #returns valid port number


if __name__ == "__main__":
  main()
# server.py
# The helpdesk side of the chat. It waits for an employee to connect,
# lets the chatbot answer their questions, creates support tickets,
# and lets the technician type messages to the employee.
# How to run: python3 server.py <port>   e.g. python3 server.py 5000

import json        # for saving tickets to a file
import os          # for checking if the ticket file exists
import socket      # for the network connection (TCP)
import sys         # for reading the port number typed after the file name
import threading   # so the server can chat and accept employees at the same time
from datetime import datetime  # for timestamps

from chatbot import chatbot_response, is_follow_up  # the bot's answers (chatbot.py)

# The file where all support tickets are saved (kept on the server only).
TICKET_FILE = "tickets.json"
# The employee who is connected right now (None means nobody is connected).
client = None


# Gives the current time, e.g. 14:05:32, to show next to each message.
def timestamp():
    return datetime.now().strftime("%H:%M:%S")


# Sends a line of text to the connected employee (if there is one).
def send(text):
    conn = client
    if conn:
        try:
            conn.sendall((text + "\n").encode())
        except OSError:
            pass  # the employee already left, so just ignore it


# Reads all saved tickets from the ticket file.
# If the file doesn't exist yet, there are no tickets.
def load_tickets():
    if os.path.exists(TICKET_FILE):
        with open(TICKET_FILE) as f:
            return json.load(f)
    return {}


# Creates a new support ticket and saves it to the file.
# Each ticket has an ID, a description, a timestamp and a status.
def create_ticket(description):
    tickets = load_tickets()
    ticket_id = "T" + str(1001 + len(tickets))  # IDs go T1001, T1002, T1003...
    tickets[ticket_id] = {
        "id": ticket_id,
        "description": description,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "status": "Open",
    }
    with open(TICKET_FILE, "w") as f:
        json.dump(tickets, f, indent=2)
    return ticket_id


# Works out what to reply to one message from the employee.
def get_reply(message, previous_message):
    # If the employee typed "status <ticket ID>", look up that ticket and show it.
    words = message.split()
    if words[0].lower() == "status":
        if len(words) < 2:
            return "To check a ticket, type: status <ticket ID>"
        ticket = load_tickets().get(words[1].upper())
        if ticket:
            return (f"Ticket {ticket['id']} | {ticket['description']} | "
                    f"Created: {ticket['timestamp']} | Status: {ticket['status']}")
        return f"No ticket found with ID {words[1]}."

    # Otherwise, ask the chatbot for an answer.
    reply, ticket_needed = chatbot_response(message)
    # If the chatbot couldn't fix the problem, create a ticket.
    if ticket_needed:
        # If the employee said "still not working", the real problem is the
        # message they sent before, so use that as the ticket description.
        if is_follow_up(message) and previous_message:
            description = previous_message
        else:
            description = message
        ticket_id = create_ticket(description)
        reply += f" I created ticket {ticket_id} for you. Check it with: status {ticket_id}"
    return reply


# Looks after one connected employee from start to finish.
def handle_client(conn):
    global client
    client = conn
    # Welcome message, including how to check a ticket and how to leave.
    send("===== Welcome to the IT Helpdesk! =====\n"
         "Describe your IT problem and the chatbot will help.\n"
         "To check a ticket, type: status <ticket ID>\n"
         "To leave the chat, type: exit")

    previous_message = None  # remembers the last message, for tickets
    while True:
        # Wait for the employee's next message.
        try:
            data = conn.recv(1024)
        except OSError:
            break  # connection lost
        if not data:
            break  # the employee disconnected
        message = data.decode().strip()
        if not message:
            continue  # ignore empty messages
        print(f"[{timestamp()}] Employee: {message}")
        # The employee wants to leave the chat.
        if message.lower() == "exit":
            break
        # Get the bot's reply, send it to the employee, and show it on the server screen.
        reply = get_reply(message, previous_message)
        previous_message = message
        send(f"[{timestamp()}] Bot: {reply}")
        print(f"[{timestamp()}] Bot: {reply}")

    # The employee left: clean up, without crashing the server.
    print("Employee disconnected. Waiting for the next one...")
    client = None
    conn.close()


# Runs in the background: keeps waiting for employees to connect, one at a time.
# When one leaves, the server is ready for the next one (no restart needed).
def accept_employees(server_socket):
    while True:
        try:
            conn, address = server_socket.accept()
        except OSError:
            break  # the server is shutting down
        print(f"Employee connected from {address[0]}")
        handle_client(conn)


# Check the port number: it must be a whole number between 1025 and 65535.
if len(sys.argv) != 2 or not sys.argv[1].isdigit() or not 1025 <= int(sys.argv[1]) <= 65535:
    print("Error: give a port number between 1025 and 65535, e.g. python3 server.py 5000")
    sys.exit(1)
port = int(sys.argv[1])

# Create the TCP server on this computer and start listening on the chosen port.
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # lets the port be reused right after a restart
try:
    server_socket.bind(("127.0.0.1", port))
except OSError:
    print(f"Error: port {port} is already in use. Try another one.")
    sys.exit(1)
server_socket.listen(1)  # one employee at a time
print(f"Helpdesk server running on port {port}. Waiting for an employee...")
print("Type a message to chat with the employee. Type /quit to shut down.")

# Start accepting employees in the background.
threading.Thread(target=accept_employees, args=(server_socket,), daemon=True).start()

# Main loop: the technician types here. Messages go to the employee.
# Typing /quit shuts the server down.
try:
    while True:
        text = input()
        if text == "/quit":
            break
        if client:
            send(f"[{timestamp()}] Technician: {text}")
        else:
            print("(No employee is connected.)")
except (KeyboardInterrupt, EOFError):
    pass  # Ctrl+C also shuts the server down

# Graceful shutdown: say goodbye to the employee, disconnect them, and close the server.
if client:
    send("The helpdesk server is shutting down. Goodbye!")
    try:
        client.shutdown(socket.SHUT_RDWR)
    except OSError:
        pass
server_socket.close()
print("\nServer shut down.")
