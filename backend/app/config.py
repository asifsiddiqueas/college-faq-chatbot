from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent
DATA_FILE = APP_DIR / "data" / "intents.json"
FRONTEND_DIR = APP_DIR.parent / "frontend"

MAX_MESSAGE_LENGTH = 300

# A match needs at least this score 0 to 1, and must beat the closest intent by Minimum Gap, else the Chatbot will give a Fallback reply...
MATCH_THRESHOLD = 0.7
MIN_GAP = 0.08

# These are the filler words that don't tells us what the student is asking about...
FILLER_WORDS = {
    "the", "a", "an", "is", "are", "am", "was", "do", "does", "did", "i", "me",
    "my", "you", "your", "we", "can", "could", "would", "will", "to", "of",
    "for", "in", "on", "at", "and", "or", "please", "pls", "plz", "tell",
    "give", "want", "need", "know", "there", "here", "this", "that", "it",
    "be", "have", "has", "about", "what", "wat", "wht", "u", "ur", "bot", "Chatbot",
    "chatbot", "by", "with", "from", "if", "like", "see", "find", "show", "get", "take", "any", "so", "redirect",
}
# The Quesstioning words matter a little, but should never be the only things that matches...
QUESTION_WORDS = {"how", "where", "when", "why", "which", "who"}

# Spelling differences, synonyms and abbrivations are folded into one words.
# Here keys are written in the way they will look after the plurals are removed...
SYNONYMS = {
    "administration": "admin",
    "administrative": "admin",
    "cost": "fee",
    "price": "fee",
    "charge": "fee",
    "tuition": "fee",
    "time": "timing",
    "sem": "semester",
    "first": "1st",
    "second": "2nd",
    "third": "3rd",
    "fourth": "4th",
    "programme": "program",
    "honor": "honour",
    "hon": "honour",
    "conversion": "convert",
    "converted": "convert",
    "higher": "high",
    "expensive": "high",
    "leave": "exit",
    "borrow": "issue",
    "validity": "valid",
    "make": "create",
    "offered": "offer",
    "offering": "offer",
    "hostal": "hostel",
}

# This will give a fallback reply for the Courses which are not available in database, it will give a fallback reply instead of guessing...
OTHER_PROGRAMMES = {
    "bca", "mca", "bba", "mba", "btech", "mtech", "llb", "llm", "mbbs",
    "bpharm", "bed", "bsw", "bfa", "bhm",
}

FALLBACK_REPLY = (
    "Sorry, I don't have that info in my current database. Please reach out "
    "to the relevant department."
)

PROGRAMME_REPLY = (
    "I don't have details on that programme. Ask \"What courses are offered "
    "here?\" to check the available options."
)