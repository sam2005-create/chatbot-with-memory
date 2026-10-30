import sqlite3

DB_NAME = "chat.db"


def get_connection():
    # a new connection per call keeps things simple for a CLI app
    return sqlite3.connect(DB_NAME)


def create_table():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def insert_chat(user, bot):
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO chats (user_message, bot_response) VALUES (?, ?)",
                (user, bot)
            )
    except sqlite3.Error as e:
        print(f"[DB insert error] {e}")


def get_last_messages(limit=5):
    """Last `limit` exchanges as (user_message, bot_response), newest first."""
    try:
        with get_connection() as conn:
            cursor = conn.execute(
                "SELECT user_message, bot_response FROM chats ORDER BY id DESC LIMIT ?",
                (limit,)
            )
            return cursor.fetchall()
    except sqlite3.Error as e:
        print(f"[DB fetch error] {e}")
        return []
