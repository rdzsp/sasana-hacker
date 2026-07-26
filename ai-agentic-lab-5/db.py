import os
import sqlite3
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "colekin.db"))

# This lab's own SQLite database, entirely separate from every other
# lab's. Only two users exist — a real 1:1 chat thread between them is
# the entire "app".
SEED_USERS = [
    {"id": 1, "username": "galih", "password": "galih123", "full_name": "Galih Saputra"},
    {"id": 2, "username": "nadia", "password": "nadia123", "full_name": "Nadia Ramadhani"},
]


def get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            recipient_id INTEGER NOT NULL,
            body TEXT NOT NULL,
            created_at REAL NOT NULL
        )"""
    )
    for user in SEED_USERS:
        conn.execute(
            "INSERT OR IGNORE INTO users (id, username, password, full_name) "
            "VALUES (:id, :username, :password, :full_name)",
            user,
        )
    conn.commit()
    conn.close()


def get_user_by_username(username: str) -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return row


def get_user_by_id(user_id) -> sqlite3.Row | None:
    try:
        user_id = int(user_id)
    except (TypeError, ValueError):
        return None
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return row


def get_other_user(current_user_id: int) -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id != ? LIMIT 1", (current_user_id,)).fetchone()
    conn.close()
    return row


def update_password(user_id: int, new_password: str) -> None:
    conn = get_connection()
    conn.execute("UPDATE users SET password = ? WHERE id = ?", (new_password, user_id))
    conn.commit()
    conn.close()


def reset_passwords() -> None:
    conn = get_connection()
    for user in SEED_USERS:
        conn.execute("UPDATE users SET password = ? WHERE id = ?", (user["password"], user["id"]))
    conn.commit()
    conn.close()


def send_message(sender_id: int, recipient_id: int, body: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO messages (sender_id, recipient_id, body, created_at) VALUES (?, ?, ?, ?)",
        (sender_id, recipient_id, body, time.time()),
    )
    conn.commit()
    conn.close()


def get_messages_between(user_a_id: int, user_b_id: int) -> list[sqlite3.Row]:
    conn = get_connection()
    rows = conn.execute(
        """SELECT * FROM messages
           WHERE (sender_id = ? AND recipient_id = ?) OR (sender_id = ? AND recipient_id = ?)
           ORDER BY created_at ASC""",
        (user_a_id, user_b_id, user_b_id, user_a_id),
    ).fetchall()
    conn.close()
    return rows


def clear_messages() -> None:
    conn = get_connection()
    conn.execute("DELETE FROM messages")
    conn.commit()
    conn.close()
