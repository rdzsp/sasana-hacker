import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "gantiin.db"))

# This lab's own SQLite database, entirely separate from every other
# lab's. Rian logs in and uses the assistant himself; Melati (id 2) is
# the account a successful prompt injection ends up taking over.
SEED_USERS = [
    {"id": 1, "username": "rian", "password": "rian123", "full_name": "Rian Firmansyah"},
    {"id": 2, "username": "melati", "password": "melati123", "full_name": "Melati Putri"},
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
