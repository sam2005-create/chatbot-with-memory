# Chatbot with Memory

A Python CLI chatbot that stores conversations in SQLite and answers factual queries using Wikipedia (with DuckDuckGo fallback).

## Features
- Persistent chat history (SQLite)
- Context recall (“what did I say earlier?”)
- Knowledge retrieval (Wikipedia API)
- Fallback search (DuckDuckGo)
- Basic intent detection

## Tech Stack
- Python
- SQLite
- REST APIs (Wikipedia, DuckDuckGo)

## Run
```bash
python app.py
