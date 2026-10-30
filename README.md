# Chatbot with Memory

A command-line chatbot in Python that remembers your conversation and answers factual questions by looking them up on Wikipedia, with DuckDuckGo as a backup.

Every message is saved to a SQLite database, so the bot can tell you what you said earlier, even after you restart it.

## What it does

- Factual questions ("who was APJ Abdul Kalam?", "tell me about Bhubaneswar") get a short answer from Wikipedia. If Wikipedia has nothing, it tries DuckDuckGo's instant answer API.
- Ask "what did I say earlier?" and it lists your last few messages in order.
- Greetings and small talk ("hi", "how are you") get a normal reply and aren't sent off as searches.
- Anything else gets a hint about what you can ask.

## Example

```
You: who was APJ Abdul Kalam?
Bot: Avul Pakir Jainulabdeen Abdul Kalam was an Indian aerospace engineer and science administrator who served as president of India from 2002 to 2007. ...

You: I have a football match tomorrow
Bot: Not sure what to say to that. Ask me something like "who was APJ Abdul Kalam", or ask "what did I say earlier?"

You: what did I say earlier?
Bot: Here's what you said recently:
  - who was APJ Abdul Kalam?
  - I have a football match tomorrow
```

## How it works

- `app.py` runs the chat loop and saves each message and reply once.
- `chatbot.py` decides what kind of message it is. Memory questions are checked first, then small talk, then question words like who/what/when or "tell me about". After that it calls the right source.
- `database.py` handles the SQLite table (`chat.db`).

Wikipedia lookups take two calls: one to find the best matching article title, then one to get that article's summary.

## Running it

```bash
pip install -r requirements.txt
python app.py
```

Type `exit`, `quit` or `bye` to stop.

## Tests

```bash
python -m pytest
```

The tests swap out the web lookups, so they run without internet.

## Demo

Screen recording: https://drive.google.com/drive/folders/1p-P0C4HaQ6i0PUxffTQTY1YXcwwR0hBO?usp=sharing

## Limitations

The intent detection is keyword based, so it won't understand everything. It also has no language model, so it can't hold a real conversation. Adding an LLM that reads the saved history before replying would be the obvious next step.
