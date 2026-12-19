# The CLI Based code will be here soon...

import sys
from pathlib import Path

# The code will support both running directly or using python -m...
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rapidfuzz import fuzz, process

from backend.app import config
from backend.app.services.matcher import RESPONSES, clean_text, get_bot_response

CONTACT_SUFFIX = "_department_contact"
EXIT_WORDS = {"exit", "quit", "bye", "goodbye"}
DECLINE_WORDS = {"no", "none", "no thanks", "nothing"}

# If any of these are found in Question, that means the student is asking how to reach someone...
CONTACT_WORDS = {"contact", "phone", "number", "email", "department", "dept"}

# These words will be ignored while picking the department name out of the sentences...
IGNORED_WORDS = CONTACT_WORDS | {
    "the", "of", "for", "me", "i", "a", "what", "is", "give", "want", "need",
    "please", "pls", "details", "info", "id", "no", "no." "show", "tell", "can", "get",
}

#  As the Developer have limited contact details  for now, we will update in future...
DEPARTMENTS = {
    tag[: -len(CONTACT_SUFFIX)].replace("_", " "): tag
    for tag in RESPONSES
    if tag.endswith(CONTACT_SUFFIX)
}

# These are the short forms which students may type, mapped to the full names above...
DEPARTMENT_SYNONYMS = {
    "admissions": "admission",
    "exam": "examination",
    "exams": "examination",
    "account": "accounts",
    "placement": "training and placement",
    "placements": "training and placement",
    "training placement": "training and placement",
    "tpo": "training and placement",
    "cs": "computer science",
    "computer": "computer science",
    "maths": "mathematics",
    "math": "mathematics",
    "pol science": "political science",
    "pol sci": "political science",
    "eco": "economics",
    "sports": "physical education",
    "physical ed": "physical education",
}

FOLLOW_UP = (
    "Ask me other, College related info??? "
)

def department_list():
    return ", ".join(name.title() for name in DEPARTMENTS)

def find_department(message):
    # This function will return the department named in the message, or none....
    name = " ".join(w for w in clean_text(message).split() if w not in IGNORED_WORDS)
    name = DEPARTMENT_SYNONYMS.get(name, name)
    if name in DEPARTMENTS:
        return name
    # This will allow small typos such as chemestry or related department types.
    match = process.extractOne(name, list(DEPARTMENTS), scorer=fuzz.ratio, score_cutoff=85)
    return match[0] if match else None

def reply_to(message, awaiting_department):

    # This will return a reply, whether we are now waiting for a department name...
    words = clean_text(message).split()
    asks_contact = bool(set(words) & CONTACT_WORDS)

    if awaiting_department and " ".join(words) in DECLINE_WORDS:
        return "Okay... Ask me anything else about the college.", False

    # This will resolve a bare dept name if we just ask for a contact...
    if asks_contact or awaiting_department:
        department = find_department(message)
        if department:
            return RESPONSES[DEPARTMENTS[department]][0], False

    tag, _, reply = get_bot_response(message)
    if tag != "unknown_intent":
        return reply, False

    if asks_contact or (awaiting_department and len(words) <= 3):
        return (
            "I don't have a specific details for that one. Try Typing: Available departments, to see the list..."
            f"{department_list()}.",
            True,
        )
    return f"{reply}\n\n{FOLLOW_UP}", True

def main():
    # windows terminals crash on some special characters otherwise
    sys.stdout.reconfigure(errors="replace")

    print("College FAQ Chatbot is running...")
    print("Hey... Ask me any college related question or type 'exit' to quit.\n")

    awaiting_department = False
    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSLC Helpdesk: Keep Exploring, Goodbye...")
            break

        if not message:
            continue
        if " ".join(clean_text(message).split()) in EXIT_WORDS:
            print("SLC Helpdesk: Keep Exploring Goodbye...")
            break
        if len(message) > config.MAX_MESSAGE_LENGTH:
            print(f"SLC Helpdesk: Please keep it under {config.MAX_MESSAGE_LENGTH} characters.\n")
            continue

        reply, awaiting_department = reply_to(message, awaiting_department)
        print(f"SLC Helpdesk: {reply}\n")


if __name__ == "__main__":
    main()