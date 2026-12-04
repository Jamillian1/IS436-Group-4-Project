# Help Desk ChatBot Application

## GROUP MEMBERS
1. Kasturi Vedantham, n181@umbc.edu
2. Salman Jamil, sjamil3@umbc.edu
3. Diana Ayallew, vh60778@umbc.edu
4. Ibad Rehman, irehman1@umbc.edu
5. Jean Andre Emtcheu, jemtche1@umbc.edu

## Requirements
- Python 3
- Two terminal windows for the chat server and chat client
- Python standard libraries
- Reliable network connection

## How to Run
1. Start the server: `python proj_server.py <port>`
   (e.g. `python proj_server.py 5000`)
2. In a different terminal, start the chat client with
   the same port: `python proj_client.py <port>`
3. Chat with the helpdesk by inputting messages into
   the client (e.g. My internet is down).
4. If the chatbot cannot resolve the issue, a support
   ticket can be created.
5. Check an existing ticket by typing `status <ticket_id>`.
6. Type `/exit` in the client to disconnect.

## Implemented Features
- TCP server and client communication, welcome messages,
  and graceful exit.
- FAQ Chatbot: Matches keywords in the employee's message
  to answers for common IT problems.
- Automated Ticket Creation: Creates a support ticket
  when the chatbot cannot resolve an employee's issue.
- Unique Ticket IDs: Generates unique identifiers for
  individual support tickets.
- Ticket Validation: Validates issue descriptions before
  creating support tickets.
- Ticket Metadata: Each ticket contains a unique ID,
  description, creation timestamp, and status. Newly
  created tickets have a default status of Open.
- Persistent Ticket Storage: Support tickets are stored
  in tickets.json, allowing records to persist across
  application sessions.
- Ticket Status Lookup: Employees can retrieve the
  current status of an existing ticket using its ID.
- Ticket Management: IT support technicians can view
  existing tickets and update their statuses.
- Thread-Safe Ticket Operations: Helps prevent conflicts
  when multiple threads access or modify ticket records.
- Live IT Agent: A human IT agent can take over the chat,
  and their replies are timestamped.
- Password Check: The chatbot discourages employees
  from entering their passwords into the chat.
- Bonus: Timestamps.

## Code Structure
- `proj_server.py`: Handles TCP server connections,
  employee requests, and message routing.
- `proj_client.py`: Handles employee-side communication
  with the server.
- `proj_chatbot.py`: Handles automated responses,
  keyword matching, and escalation.
- `faq.py`: Contains the structured FAQ knowledge base
  and search functionality.
- `connectingagent.py`: Handles communication between
  employees and live IT support agents.
- `tickets.py`: Handles ticket creation, unique ID
  generation, ticket operations, and unit testing.
- `ticketdatabase.py`: Handles persistent JSON ticket
  storage, retrieval, and technician ticket management.
- `tickets.json`: Stores support ticket records.

## Limitations
- The chatbot relies on keyword matching and may not
  recognize complex or ambiguous IT questions.
- JSON-based ticket storage may become inefficient
  as the number of support tickets increases.
- Live support depends on the availability of an
  IT support technician.
- Client-server communication depends on reliable
  network connectivity.
- The current prototype does not implement a complete
  employee authentication and authorization system.
- Employee-specific ticket histories and technician
  assignments remain proposed extensions.

## Improvements
- Replace JSON-based ticket storage with a relational
  database to improve scalability and data management.
- Implement employee and technician authentication.
- Introduce role-based access control for ticket
  management operations.
- Add ticket priority levels and technician assignments.
- Implement employee-specific ticket histories.
- Improve chatbot accuracy using natural language
  processing.
- Develop a graphical or web-based user interface.
- Improve network security through encrypted
  client-server communication.
- Expand unit and integration testing to improve
  system reliability.
