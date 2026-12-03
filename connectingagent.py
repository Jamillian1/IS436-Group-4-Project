from datetime import datetime
def connect_to_agent(conn):
    # conn is the connection to the employee (the server will give it to us)

    # Tell the employee what is happening
    conn.sendall(b"Connecting you to an IT agent...\n")

    while True:
        # Wait for the employee's message
        message = conn.recv(1024).decode().strip()

        # Stop if they disconnected or typed exit
        if message == "" or message.lower() == "exit":
            print("The employee left the chat.")
            break

        # Presents the employee's message with the time
        time = datetime.now().strftime("%H:%M")
        print(f"[{time}] Employee: {message}")

        # The IT agent types a reply
        reply = input("IT agent: ")

        # Stop if the IT agent types exit, implementing a graceful exit
        if reply.lower() == "exit":
            conn.sendall(b"The agent ended the chat.\n")
            break

        #Includes the time when sending the reply to the employee
        time = datetime.now().strftime("%H:%M")
        conn.sendall(f"[{time}] {reply}\n".encode())
