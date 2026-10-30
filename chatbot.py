import re
from urllib.parse import quote

import requests

from database import get_last_messages

# Wikipedia asks API users to send a User-Agent that says who they are
HEADERS = {"User-Agent": "chatbot-with-memory/1.0 (https://github.com/sam2005-create/chatbot-with-memory)"}

SMALL_TALK = {
    "hi": "Hi! Ask me something, or tell me about your day.",
    "hello": "Hello! Ask me something, or tell me about your day.",
    "hey": "Hey! What's up?",
    "how are you": "I'm doing fine, thanks. What do you want to know?",
    "what's up": "Not much, just waiting for a question.",
    "whats up": "Not much, just waiting for a question.",
    "thanks": "You're welcome!",
    "thank you": "You're welcome!",
    "who are you": "I'm a small chatbot. I remember what you tell me and I can look things up on Wikipedia.",
    "what are you": "I'm a small chatbot. I remember what you tell me and I can look things up on Wikipedia.",
}

QUESTION_WORDS = ("who", "what", "when", "where", "which", "why", "how")
LOOKUP_PREFIXES = ("tell me about", "define", "explain")
MEMORY_PHRASES = ("what did i say", "what did i ask", "remind me", "earlier")


def search_wikipedia(query):
    """Finds the closest Wikipedia article and returns its summary, or None."""
    try:
        res = requests.get(
            "https://en.wikipedia.org/w/api.php",
            params={"action": "query", "list": "search", "srsearch": query,
                    "format": "json", "srlimit": 1},
            headers=HEADERS, timeout=5,
        )
        res.raise_for_status()
        results = res.json().get("query", {}).get("search", [])
        if not results:
            return None

        # titles can have spaces, slashes etc, so they need encoding for the URL
        title = quote(results[0]["title"].replace(" ", "_"), safe="")
        res = requests.get(f"https://en.wikipedia.org/api/rest_v1/page/summary/{title}",
                           headers=HEADERS, timeout=5)
        res.raise_for_status()
        return res.json().get("extract") or None

    except requests.RequestException as e:
        print(f"[Wikipedia error] {e}")
        return None


def search_duckduckgo(query):
    """Backup source: DuckDuckGo's instant answer API."""
    try:
        res = requests.get(
            "https://api.duckduckgo.com/",
            params={"q": query, "format": "json", "no_html": "1", "skip_disambig": "1"},
            headers=HEADERS, timeout=5,
        )
        res.raise_for_status()
        return res.json().get("AbstractText") or None

    except requests.RequestException as e:
        print(f"[DuckDuckGo error] {e}")
        return None


def normalise(text):
    return " ".join(re.findall(r"[a-z0-9']+", text.lower()))


def starts_with_phrase(text, phrase):
    return text == phrase or text.startswith(phrase + " ")


def small_talk_reply(text):
    text = normalise(text)
    for phrase, reply in SMALL_TALK.items():
        if starts_with_phrase(text, phrase):
            return reply
    return None


def is_memory_question(text):
    text = normalise(text)
    return any(phrase in text for phrase in MEMORY_PHRASES)


def knowledge_query(text):
    """Returns what to search for if this looks like a factual question, else None."""
    clean = normalise(text)
    for prefix in LOOKUP_PREFIXES:
        if starts_with_phrase(clean, prefix):
            return clean[len(prefix):].strip() or None
    if clean.split(" ")[0] in QUESTION_WORDS:
        return text.strip().rstrip("?")
    return None


def recall_messages(limit=5):
    # skip the "what did I say" questions themselves, they're not useful to repeat
    rows = get_last_messages(limit=limit * 4)
    said = [row[0] for row in rows if not is_memory_question(row[0])][:limit]
    return list(reversed(said))  # oldest first, the order they were said


def generate_response(user_input):
    user_input = user_input.strip()

    if is_memory_question(user_input):
        said = recall_messages()
        if not said:
            return "You haven't told me anything yet."
        return "Here's what you said recently:\n" + "\n".join(f"  - {msg}" for msg in said)

    reply = small_talk_reply(user_input)
    if reply:
        return reply

    query = knowledge_query(user_input)
    if query:
        answer = search_wikipedia(query) or search_duckduckgo(query)
        return answer or "I couldn't find a clear answer. Try asking it a different way."

    return "Not sure what to say to that. Ask me something like \"who was APJ Abdul Kalam\", or ask \"what did I say earlier?\""
