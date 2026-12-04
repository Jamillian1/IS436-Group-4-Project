# IS436 IT Helpdesk

A Python TCP chat application with automated FAQs, support ticket creation and live agent support. Python 3.10 or newer is recommended. No pip packages, API keys or separate database server are required. Tkinter must be installed for the optional GUI (included in the standard Windows Python installer). Use only fictional information in this classroom demo.

## Quick start (macOS)

1. Install Python 3.10 or newer from https://www.python.org/downloads/macos/ (the python.org installer includes Tkinter). Extract the ZIP using Finder.
2. Open `Start Helpdesk.command` to launch both the server and graphical client. Keep the Terminal window open for live IT support. To launch separately, open `Start Server.command` first and then `Start Client.command` (or `Start Console Client.command`).
3. Open `Start Client.command` again to demonstrate simultaneous users. In the server Terminal, type `/shutdown` when finished.

If Finder does not launch the scripts, open Terminal, type `cd `, drag the extracted project folder into Terminal, then press Return. Run:

```bash
chmod +x ./*.command
./"Start Helpdesk.command"
```

You can also bypass the launchers completely by running `python3 start_mac.py` or using two Terminal windows in the project folder:

```bash
# Terminal 1
python3 server.py 5000
# Terminal 2
python3 clientgui.py 5000
# Or use the console client instead
python3 client.py 5000
```

If Tkinter is missing, run `python3 -m tkinter` to check it and install the official Python package if needed. The console client does not require Tkinter. If port 5000 is busy, run `python3 start_mac.py 5001`, or start both programs manually with the same alternate port.

Run tests with `python3 -m unittest discover -s tests -v`. The Mac launchers are packaged with executable permissions; actual Finder and native macOS GUI behavior still need to be verified on a Mac.

## Quick start (Windows)

1. Extract the entire ZIP file into one folder.
2. Double-click `Start Server.bat`. Keep its console open; it is the live IT agent workstation.
3. Double-click `Start Client.bat` to open the GUI, or `Start Console Client.bat` to use the terminal.
4. Open the client launcher again to demonstrate simultaneous users.
5. Type `exit` or use Disconnect to leave a session. Enter `/shutdown` at the server console to close the server.

Alternatively, run these commands in separate terminals inside the extracted folder:

```powershell
python server.py 5000
python clientgui.py 5000
python client.py 5000
```

The port must be an integer from 1025 through 65535. If 5000 is occupied, choose another valid port for both server and clients. If `python` is unavailable on Windows, try `py -3` instead. On Linux, install the distribution's Python Tk package if needed, or use the console client.

### Two computers on a trusted local network

On the server machine, run `python server.py 5000 --host 0.0.0.0`. Find its LAN IPv4 address (for example, `ipconfig` on Windows). On the other computer, run `python clientgui.py 5000 --host SERVER_IP` (replace SERVER_IP with the actual address). Allow inbound TCP 5000 on the private firewall only if required. Do not expose this classroom application to the internet. The default is loopback-only, with no authentication or encryption.

## Client commands

| Command | Action |
|---|---|
| `/help` | List commands |
| `/faq` | List the 20 seeded FAQ questions; type a question to get an answer |
| `/agent` | Request a real person at the server console |
| `/bot` | Return to the chatbot or cancel an agent request |
| `/ticket` | Start a guided ticket form |
| `/cancel` | Cancel the ticket form |
| `/mytickets` | Show tickets created in the current session |
| `/room` | Join the public room; normal messages broadcast to everyone in it |
| `/leave` | Leave the public room |
| `/rate 5` | Save a feedback rating (1–5) |
| `exit` | Disconnect |

## Live agent and ticket demonstration

- Client: type `My VPN is not working`, then `no`, then `/agent`.
- Server: type `/queue`. Copy the actual displayed CHAT-ID, then type `/accept CHAT-ID` with that ID. Type a normal response in the server console. Messages from the client appear in the console; agent replies arrive in that client's window. Use `/select CHAT-ID` to switch accepted chats and `/end` to return the selected client to the chatbot.
- Client: type `/ticket`, then provide the following example inputs, one at a time: `Demo User`, `demo@example.com`, `3` (Network), `VPN fails to connect`, `3` (High). Save the displayed INC number.
- Server: `/tickets` lists requests. Run `/status INC000001 In Progress` (replace INC000001 with your actual number). Use `/status INC000001 Resolved | VPN client restarted` to add a resolution note. `/export` writes a CSV report.
- Client: `/mytickets` displays the current status for tickets created in that session. The server retains tickets after restart.
- Open two clients and type `/room` in both. Send a normal message in one and confirm that the other receives it. A third client outside the room should remain private.

## Files and components

- `server.py`: multithreaded TCP server, session routing, room broadcasts and shutdown.
- `client.py`: console client and shared connection class.
- `clientgui.py`: Tkinter client with FAQ, live support and ticket shortcuts.
- `protocol.py`: newline-framed JSON messages, port validation and display format.
- `faq.py`: FAQ seed entries and keyword/fuzzy matching.
- `database.py`: persistent SQLite FAQ and ticket/feedback tables.
- `chatbot.py`: FAQ lookup and troubleshooting follow-up.
- `tickets.py`: guided ticket form prompts, validation and formatting.
- `agent.py`: server console, queue, ticket status, notes and CSV export.
- `tests/test_helpdesk.py`: automated database and network integration tests.

On first launch, `data/faq.db`, `data/tickets.db` and `logs/chatlogs.txt` are created. Reports appear under `reports/` after export. These runtime files are excluded from Git. To reset demo data, shut down the server and remove these generated directories (this permanently removes the stored data).

## Core and bonus features

Core: command-line port argument and validation, TCP listening and acceptance, welcome message, two-way client/server console chat through live agent mode, graceful disconnect and shutdown, and explanatory comments.

Explicit rubric bonuses: multiple simultaneous clients and public-room broadcasting, unique chat IDs, UTC message timestamps, Tkinter graphical client, and server-side chat logging. Additional features: FAQ and ticket databases, guided chatbot and fuzzy matching, agent waiting queue, ticket tracking and resolution notes, CSV export, and satisfaction ratings. The instructor determines how much extra credit each earns, up to the stated cap.

## Testing

```powershell
python -m unittest discover -s tests -v
```

The six automated tests cover database persistence, matching and validation, actual TCP messages, ticket creation and status updates, session isolation, feedback, live agent escalation, broadcasting, message framing, cancellation and shutdown. The console and GUI were also smoke-tested on Linux. Windows launchers and separate-computer LAN operation should be verified by the group.

## Limitations

This is a classroom reference implementation, not production support software. There is no user authentication, TLS, access control beyond the local server operator, graphical technician dashboard, or authenticated ticket lookup across sessions. Chat messages are logged in plaintext; do not enter real personal information, passwords or sensitive data. The bot is rule-based, not a generative AI service. Multiple simultaneous sessions are supported, but the technician selects one conversation at a time in the console.

## Course submission and disclosure

The course overview allows AI assistance but prohibits direct copying and pasting, and the coding requirements require disclosure in the report plus relevant chat logs. This reference implementation was generated with ChatGPT assistance. The group must study, adapt, verify and explain it, document its own contributions, cite AI assistance in place as required, and attach the relevant interactions. Complete the report with your actual group name, members and campus IDs; maintain the code in the group GitHub repository and share it with the instructor and TAs. Include the required slides and other deliverables separately.
