# client.py
# The employee's side of the chat. It connects to the helpdesk server,
# lets the employee type messages, and shows the replies as they arrive.
# How to run: python3 client.py <port>   e.g. python3 client.py 5000

import socket      # for the network connection (TCP)
import sys         # for reading the port number typed after the file name
import threading   # so we can receive messages while also typing
import time        # for a short pause before closing

# Becomes False once the employee chooses to leave, so we don't show a
# "disconnected" warning when the employee left on purpose.
running = True


# Runs in the background the whole time: waits for messages from the server
# and prints them on screen as soon as they arrive.
def receive_messages(sock):
    while True:
        try:
            data = sock.recv(1024)  # wait for the next message
        except OSError:
            break  # the connection was closed
        if not data:
            break  # the server closed the connection
        print(data.decode(), end="")
    # If the employee did not type "exit", the server must have gone away.
    if running:
        print("Disconnected from the server. Press Enter to close.")


# Check the port number: it must be a whole number between 1025 and 65535.
if len(sys.argv) != 2 or not sys.argv[1].isdigit() or not 1025 <= int(sys.argv[1]) <= 65535:
    print("Error: give a port number between 1025 and 65535, e.g. python3 client.py 5000")
    sys.exit(1)
port = int(sys.argv[1])

# Create a TCP connection and connect to the server on this computer.
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    sock.connect(("127.0.0.1", port))
except OSError:
    # The server is not running, or the port number is wrong.
    print(f"Error: could not connect to the server on port {port}. Is it running?")
    sys.exit(1)

# Start the background listener, so replies show up while the employee is typing.
receiver = threading.Thread(target=receive_messages, args=(sock,), daemon=True)
receiver.start()

# Main loop: read what the employee types and send it to the server.
while receiver.is_alive():
    try:
        message = input()
    except (KeyboardInterrupt, EOFError):
        message = "exit"  # Ctrl+C counts as leaving the chat
    # Stop if the server disconnected while we were waiting for input.
    if not receiver.is_alive():
        break
    # Don't send empty lines.
    if not message.strip():
        continue
    sock.sendall(message.encode())
    # The employee typed "exit": leave the chat cleanly.
    if message.strip().lower() == "exit":
        running = False
        time.sleep(0.5)  # short pause so the server gets the message first
        break

# Close the connection and say goodbye.
sock.close()
print("You have left the chat.")

