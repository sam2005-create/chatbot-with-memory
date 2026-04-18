import sqlite3

DB_NAME = "chat.db"

# ─── Setup ────────────────────────────────────────────────────────────────────
def get_connection():
    """Opens a fresh connection for each operation — safe and simple."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row   # lets you access columns by name if needed
    return conn

def create_table():
    """Creates the chats table if it doesn't already exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chats (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

# Auto-create table when this module is first imported
create_table()

# ─── Insert ───────────────────────────────────────────────────────────────────
def insert_chat(user: str, bot: str) -> None:
    """Saves one exchange to the database."""
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO chats (user_message, bot_response) VALUES (?, ?)",
                (user, bot)
            )
            conn.commit()
    except sqlite3.Error as e:
        print(f"[DB insert error] {e}")

# ─── Fetch ────────────────────────────────────────────────────────────────────
def get_last_messages(limit: int = 5) -> list[tuple]:
    """Returns the last `limit` exchanges, newest first."""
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