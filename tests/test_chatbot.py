import pytest

import chatbot
import database


@pytest.fixture
def temp_db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_NAME", str(tmp_path / "chat.db"))
    database.create_table()


@pytest.fixture
def no_internet(monkeypatch):
    searched = []
    monkeypatch.setattr(chatbot, "search_wikipedia", lambda q: searched.append(q) or "wiki answer")
    monkeypatch.setattr(chatbot, "search_duckduckgo", lambda q: None)
    return searched


def test_small_talk_is_not_sent_to_wikipedia(temp_db, no_internet):
    assert chatbot.generate_response("How are you?") == "I'm doing fine, thanks. What do you want to know?"
    assert chatbot.generate_response("hi there").startswith("Hi!")
    assert no_internet == []


def test_hi_does_not_match_words_starting_with_hi(temp_db, no_internet):
    assert chatbot.generate_response("history of rome") != chatbot.SMALL_TALK["hi"]


def test_factual_questions_go_to_wikipedia(temp_db, no_internet):
    assert chatbot.generate_response("Who was APJ Abdul Kalam?") == "wiki answer"
    assert chatbot.generate_response("tell me about Bhubaneswar") == "wiki answer"
    assert no_internet == ["Who was APJ Abdul Kalam", "bhubaneswar"]


def test_memory_recall_has_no_duplicates(temp_db, no_internet):
    for msg in ["I like cricket", "my exam is on friday"]:
        database.insert_chat(msg, chatbot.generate_response(msg))
    database.insert_chat("what did I say earlier?", "...")

    reply = chatbot.generate_response("what did I say earlier?")
    assert reply == "Here's what you said recently:\n  - I like cricket\n  - my exam is on friday"


def test_memory_with_empty_history(temp_db):
    assert chatbot.generate_response("remind me what I said") == "You haven't told me anything yet."
