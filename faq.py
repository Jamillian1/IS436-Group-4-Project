# FAQ.py --> FAQ Database for IT Helpdesk Chatbot
# diagrams to base off:
#   ERD: FAQ_Article entity, article_id, category, question, answer
#   DFD: FAQ Database, the "FAQ Search" and "FAQ Answer" data flows

# this is dictionary containing many dictonaries
# each has a key word which is the cateogory and the inner dictionary contains the data
FAQ_ARTICLE = {
    "password": {
        "article_id": 1,
        #these are keywords that a user could type instead which pertains to this topic
        "keywords": ["password", "login", "forgot", "locked out"],
        "question": "How do I reset my password?", # a potential question that a user can ask
        "answer": (
            "To reset your password:\n"
            "1. find login page\n"
            "2. click on 'Forgot Password'\n"
            "3. follow link sent to your email and if the email isn't recieved within 10 minutes, fill out 'Help Ticket' to contact the helpdesk"
        )
    },
    
    "wifi": {
        "article_id": 2,
        "keywords": ["wifi", "wi-fi",  "internet", "network"],
        "question": "My wi-fi is not working, what do I do?",
        "answer": (
            "For Wi-Fi problems:\n"
            "1. turn your Wi-Fi off and on again\n"
            "2. forget the network and reconnect\n"
            "3. restart your device and if it still fails, fill out 'Help Ticket'"
        )
    },
    "software": {
        "article_id": 3,
        "keywords": ["software", "program", "app", "crash"],
        "question": "A program isn't opening and the website crashed. What do I do?",
        "answer": (
            "For software problems:\n"
            "1. close and reopen the program\n"
            "2. restart your computer\n"
            "3. check for updates and if it still fails, fill out 'Help Ticket'"
        )
    },
    "printer": {
        "article_id": 4,
        "keywords": ["printer", "print", "paper"],
        "question": "Why isn't my printer printing?",
        "answer": (
            "For printer problems:\n"
            "1. check if it is on and has paper\n"
            "2. cancel any stuck print jobs\n"
            "3. restart the printer and if it still fails, fill out 'Help Ticket'"
        )
    },
    "vpn": {
        "article_id": 5,
        "keywords": ["vpn"],
        "question": "I am unable connect to the VPN, what do I do?",
        "answer": (
            "For VPN problems:\n"
            "1. check your internet connection first\n"
            "2. make sure you close and reopen the VPN app\n"
            "3. restart your computer and if it still fails, fill out 'Help Ticket'"
        )
    }
}

# this search function is used to look for any matches 
def faq_search(user_input):
    # we lowercase the user input so that any capital letters don't hinder any potential matches
    user_input = user_input.lower()
    # category is the outer or 'x' and info is the inner or 'y'
    # we search throuh the article
    for x, y in FAQ_ARTICLE.items():
        # we then search for each keyword inisde user's input
        for word in y["keywords"]:
            if word in user_input:
                # when match is found, we return the article with the proper fields (from the ERD)
                return {
                    "article_id": y["article_id"],
                    "category": x,
                    "question": y["question"],
                    "answer": y["answer"]
                }

    return None # no match


# this function is for telling the user the questions they can ask
def main_questions():
    # when faq_search returns None, this response is triggered
    frequent_questions = "It is beyond my scope to answer that. Instead, I can help you with these questions:\n"
    # accessing inner dictonary
    for info in FAQ_ARTICLE.values():
        frequent_questions = frequent_questions + "- " + info["question"] + "\n"
    frequent_questions = frequent_questions + "Or type 'Help Ticket' to contact the helpdesk."
    
    return frequent_questions

