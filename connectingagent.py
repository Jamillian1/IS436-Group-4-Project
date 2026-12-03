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

        print("Employee:", message)

        # The IT agent types a reply
        reply = input("IT agent: ")

        # Stop if the IT agent types exit
        if reply.lower() == "exit":
            conn.sendall(b"The agent ended the chat.\n")
            break

        # Otherwise, send the reply to the employee
        conn.sendall((reply + "\n").encode())
