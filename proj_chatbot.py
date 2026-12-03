# chatbot.py
# The "brain" of the helpdesk bot. It reads what the employee typed,
# looks for keywords, and picks a ready-made troubleshooting answer.

# List of common IT problems.
# Each entry has: (words to look for, the answer to give back).
FAQ = [
    (["password"], "To reset your password, go to the login page, click 'Forgot Password' "
                   "and follow the steps. Never share your password with anyone."),
    (["wifi", "wi-fi", "internet", "network"], "Turn Wi-Fi off and on again, restart your "
                   "computer, then reconnect to the network."),
    (["email", "outlook"], "Check your internet connection, then close and reopen your email app."),
    (["login", "log in", "sign in"], "Check your username, make sure Caps Lock is off, "
                   "or use 'Forgot Password' on the login page."),
    (["print"], "Check that the printer is on and has paper, clear the print queue, and try again."),
    (["slow", "freez"], "Close programs you are not using and restart your computer."),
    (["crash", "error"], "Save your work, restart the program, and check for updates."),
    (["software", "install", "update"], "Restart the program and check for updates. "
                   "Ask IT before installing new software."),
]

# Phrases that mean "the bot's answer didn't fix my problem".
FOLLOW_UPS = ["still not working", "not resolved", "didn't work", "ticket"]


# Returns True if the employee is saying the problem is still not fixed.
def is_follow_up(message):
    return any(phrase in message.lower() for phrase in FOLLOW_UPS)


# Works out the bot's reply to one message.
# Gives back two things: the reply text, and True/False for "should a ticket be created?"
def chatbot_response(message):
    # Make the message lowercase and remove extra spaces so matching is easier.
    text = message.lower().strip()

    # Safety check: if the employee seems to be typing their actual password, stop them.
    if "password is" in text or "password:" in text:
        return "Please never type your password here. Type 'password' for reset steps.", False

    # The earlier answer didn't help, so ask for a support ticket to be made.
    if is_follow_up(text):
        return "Sorry that didn't help.", True

    # Go through the FAQ list and give the first answer whose keyword appears in the message.
    for keywords, answer in FAQ:
        for keyword in keywords:
            if keyword in text:
                return answer + " If this doesn't fix it, type 'still not working'.", False

    # If the message starts with a greeting, say hello back.
    first_word = text.split()[0] if text else ""
    if first_word in ["hi", "hello", "hey"]:
        return "Hello! What IT problem can I help you with?", False

    # If the employee says thanks, reply politely.
    if "thank" in text:
        return "You're welcome! Type 'exit' to leave the chat.", False

    # Nothing matched, so the bot can't solve it: ask for a support ticket to be made.
    return "Sorry, I couldn't find a fix for that.", True
