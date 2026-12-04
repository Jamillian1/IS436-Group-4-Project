# Help Desk ChatBot Application

## GROUP MEMBERS
1. Kasturi Vedantham, n181@umbc.edu
2. Salman Jamil, sjamil3@umbc.edu
3. Diana Ayallew, vh60778@umbc.edu
4. Ibad Rehman, irehman1@umbc.edu
5. Jean Andre Emtcheu, jemtche1@umbc.edu

## Requirements
- Python 3
- Two Terminal windows for chat server and chat client

## How to Run
1. Start server: `python proj_server.py <port>` (e.g. python pro_server.py 5000)
2. In a different terminal, start the chat client with same port: `python proj_client.py <port>`
3. Chat with helpdesk by inputting messages into the client (e.g. My internet is down)
4. Typing "/exit" in the client to disconnect



## Implemented Features
- server, client, welcome messages, graceful exit
- FAQ Chatbot, matches keywords in the employee's message to answers for common IT problems
- Support Tickets, when the bot is unable to fix the problem, a ticket is saved to tickets.json and it can be checked by typing the status
- Live IT agent, a Human IT agent will take over the chat and their replies are timestamped
- Password check, the chatbot will halt the employee from inputting their password into the chat  
- Bonus: Timestamps

## Limiations

## Improvements

