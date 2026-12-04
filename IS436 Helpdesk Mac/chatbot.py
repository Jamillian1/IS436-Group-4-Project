"""Rule-based chatbot with a follow-up step."""
from faq import find_answer


def respond(text, database, awaiting_feedback=False):
    normalized = text.strip().casefold()
    if awaiting_feedback:
        if normalized in ('yes', 'y', 'fixed', 'resolved'):
            return 'Glad it worked! Type /rate 1-5 to leave feedback or ask another question.', False
        if normalized in ('no', 'n', 'not fixed', 'still broken'):
            return 'Sorry that did not solve it. Type /agent for live support or /ticket to create a ticket.', False
    if normalized in ('hello', 'hi', 'hey'):
        return 'Hello! Describe your IT issue or type /help for options.', False
    match = find_answer(text, database.faqs())
    if match:
        return match['answer'] + '\nDid this resolve your issue? (yes/no)', True
    return 'I could not find a matching FAQ. Try describing the issue differently, type /agent, or type /ticket.', False
