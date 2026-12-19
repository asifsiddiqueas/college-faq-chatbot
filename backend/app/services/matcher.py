import json
import math
import random
import re

from rapidfuzz import fuzz, process

from backend.app import config


YEAR_FORMS = {"1": "1st", "2": "2nd", "3": "3rd", "4": "4th"}


def clean_text(text):
    text = text.lower().replace("'", "")
    text = re.sub(r"\b(what|how|where|who)s\b", r"\1", text)  # whats will give what
    text = re.sub(r"\b([a-z])\.", r"\1", text)  # b.com turns into bcom, b.sc into bsc
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\bwi fi\b", "wifi", text)
    text = re.sub(r"\b([1-4]) years?\b", lambda m: YEAR_FORMS[m.group(1)] + " year", text)
    return " ".join(text.split())


def fold_plural(word):
    if len(word) > 4 and word.endswith("ies"):
        return word[:-3] + "y"
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word


def get_words(text):
    words = []
    for word in clean_text(text).split():
        if word in config.FILLER_WORDS:
            continue
        word = fold_plural(word)
        words.append(config.SYNONYMS.get(word, word))
    return words


def load_index():
    with open(config.DATA_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    patterns = {}  # For tags or tokenization: stores tokenized patterns under each tag...
    responses = {}
    words_per_intent = {}
    for intent in data["intents"]:
        tag = intent["tag"]
        responses[tag] = intent["responses"]
        patterns[tag] = []
        words_per_intent[tag] = set()
        for pattern in intent["patterns"]:
            words = set(get_words(pattern))
            if words:
                patterns[tag].append(words)
                words_per_intent[tag] |= words

    # Rarer words gets more weights because they are more specific for matching...
    intent_counts = {}
    for words in words_per_intent.values():
        for word in words:
            intent_counts[word] = intent_counts.get(word, 0) + 1
    weights = {
        word: math.log(1 + len(words_per_intent) / count)
        for word, count in intent_counts.items()
    }

    known_words = set()
    for intent in data["intents"]:
        text = " ".join(intent["patterns"] + intent["responses"])
        known_words |= set(clean_text(text).split())

    return patterns, words_per_intent, responses, weights, known_words


PATTERNS, INTENT_WORDS, RESPONSES, WEIGHTS, KNOWN_WORDS = load_index()
UNKNOWN_WEIGHT = max(WEIGHTS.values())

# words used for spellcheck from typo (Knowledge base words + synonym keys)
CORRECTION_CHOICES = list(WEIGHTS) + list(config.SYNONYMS)

def weight(word):
    if word in config.QUESTION_WORDS:
        return 0.5
    return WEIGHTS.get(word, UNKNOWN_WEIGHT)

def correct_word(word):
    if word in WEIGHTS or word in config.SYNONYMS or len(word) < 4:
        return config.SYNONYMS.get(word, word)
    match = process.extractOne(word, CORRECTION_CHOICES, scorer=fuzz.ratio, score_cutoff=80)
    # People rarely types first letter wrong, hence match with filter out bad suggestion (In Short, First letter is usually right)...
    if match and match[0][0] == word[0]:
        return config.SYNONYMS.get(match[0], match[0])
    return word

def total_weight(words):
    return sum(weight(w) for w in words)

def score_intent(query_words, tag):
    intent_words = INTENT_WORDS[tag]
    if not (query_words & intent_words) - config.QUESTION_WORDS:
        return 0.0

    total = total_weight(query_words)
    best_pattern = 0.0
    best_precision = 0.0
    for pattern in PATTERNS[tag]:
        matched = total_weight(query_words & pattern)
        precision = matched / total_weight(pattern)
        best_precision = max(best_precision, precision)
        best_pattern = max(best_pattern, 0.75 * matched / total + 0.25 * precision)

    # The words may come from different patterns, but one pattern covering everything will be a stronger match...
    coverage = total_weight(query_words & intent_words) / total
    return max(best_pattern, 0.9 * (0.75 * coverage + 0.25 * best_precision))


def find_intent(message):
    query_words = {correct_word(w) for w in get_words(message)}
    if not query_words:
        return None, 0.0

    # Exact pattern will win for the intent even if another pattern is close...
    exact = [tag for tag, pattern_list in PATTERNS.items() if query_words in pattern_list]
    if len(exact) == 1:
        return exact[0], 1.0

    ranked = sorted(
        ((score_intent(query_words, tag), tag) for tag in PATTERNS),
        reverse=True,
    )
    best_score, best_tag = ranked[0]
    second_score = ranked[1][0]

    # gap check is good, otherwise two close intents may give random answer...
    if best_score < config.MATCH_THRESHOLD or best_score - second_score < config.MIN_GAP:
        return None, best_score
    return best_tag, best_score


def get_bot_response(user_message):
    text_words = set(clean_text(user_message).split())
    for word in text_words & config.OTHER_PROGRAMMES:
        if word not in KNOWN_WORDS:
            return "unknown_intent", 0.0, config.PROGRAMME_REPLY

    tag, score = find_intent(user_message)
    if tag is None:
        return "unknown_intent", round(score * 100, 2), config.FALLBACK_REPLY
    return tag, round(score * 100, 2), random.choice(RESPONSES[tag])
