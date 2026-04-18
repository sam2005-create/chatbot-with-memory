import requests
from database import get_last_messages, insert_chat, create_table

# ─── Wikipedia Search ─────────────────────────────────────────────────────────
def search_wikipedia(query: str) -> str | None:
    """
    Two-step Wikipedia lookup:
      1. Search for the best matching article title.
      2. Fetch its plain-English summary.
    Returns the summary string, or None if nothing useful was found.
    """
    try:
        # Step 1: find the best matching article title
        search_url = "https://en.wikipedia.org/w/api.php"
        search_params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": 1,
        }
        search_resp = requests.get(search_url, params=search_params, timeout=5)
        search_resp.raise_for_status()
        results = search_resp.json().get("query", {}).get("search", [])

        if not results:
            return None

        title = results[0]["title"]

        # Step 2: fetch the plain-English summary for that title
        summary_url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{title.replace(' ', '_')}"
        summary_resp = requests.get(summary_url, timeout=5)
        summary_resp.raise_for_status()
        data = summary_resp.json()

        return data.get("extract")          # plain text summary

    except requests.RequestException as e:
        print(f"[Wikipedia error] {e}")
        return None


# ─── DuckDuckGo Fallback ──────────────────────────────────────────────────────
def search_duckduckgo(query: str) -> str | None:
    """
    Uses the DuckDuckGo Instant Answer API as a fallback.
    Only returns a result if there is a non-empty AbstractText.
    """
    try:
        url = "https://api.duckduckgo.com/"
        params = {
            "q": query,
            "format": "json",
            "no_html": "1",
            "skip_disambig": "1",
        }
        resp = requests.get(url, params=params, timeout=5)
        resp.raise_for_status()
        data = resp.json()

        return data.get("AbstractText") or None

    except requests.RequestException as e:
        print(f"[DuckDuckGo error] {e}")
        return None


# ─── Intent Detection ─────────────────────────────────────────────────────────
KNOWLEDGE_TRIGGERS = ("who", "what", "when", "where", "which", "how")
MEMORY_TRIGGERS    = ("what did i say", "what did i ask", "remind me", "earlier")

def is_knowledge_question(text: str) -> bool:
    lower = text.lower()
    return any(lower.startswith(t) or f" {t} " in lower for t in KNOWLEDGE_TRIGGERS)

def is_memory_question(text: str) -> bool:
    lower = text.lower()
    return any(phrase in lower for phrase in MEMORY_TRIGGERS)


# ─── Main Response Generator ──────────────────────────────────────────────────
def generate_response(user_input: str) -> str:
    """
    Decides what kind of response to give, then saves the exchange to the DB.
    """
    user_input = user_input.strip()

    # 1. Memory recall — "what did I say earlier?" etc.
    if is_memory_question(user_input):
        history = get_last_messages(limit=5)
        if history:
            lines = [f"  • You: {row[0]}" for row in history]
            response = "Here's what you said recently:\n" + "\n".join(lines)
        else:
            response = "I don't have any previous messages stored yet."

    # 2. Knowledge question — search Wikipedia then DuckDuckGo
    elif is_knowledge_question(user_input):
        # Pass the full original question as the search query.
        # Wikipedia's search engine handles natural-language queries well.
        query = user_input.rstrip("?").strip()

        result = search_wikipedia(query) or search_duckduckgo(query)
        response = result if result else "I couldn't find a clear answer. Try rephrasing your question."

    # 3. Fallback — casual / conversational message
    else:
        history = get_last_messages(limit=1)
        if history:
            last_user_msg, _ = history[0]
            response = f"Got it! (You last said: \"{last_user_msg}\") — Tell me more!"
        else:
            response = "Tell me something interesting!"

    # Save this exchange so future memory lookups can find it
    insert_chat(user_input, response)
    return response


# ─── Entry Point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    create_table()
    print("Chatbot ready. Type 'quit' to exit.\n")

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit", "bye"):
            print("Bot: Goodbye!")
            break

        reply = generate_response(user_input)
        print(f"Bot: {reply}\n")