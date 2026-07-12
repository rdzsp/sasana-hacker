import os
import sqlite3

DB_PATH = os.environ.get("SQLITE_DB_PATH", "imelin.db")

DEMO_USER = {
    "email": "asep@imelin.id",
    "password": "asep123",
    "full_name": "Asep Saepudin",
    "webhook_url": "",
}


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT NOT NULL,
                webhook_url TEXT NOT NULL DEFAULT ''
            )
            """
        )
        conn.execute(
            "INSERT OR IGNORE INTO users (email, password, full_name, webhook_url) "
            "VALUES (:email, :password, :full_name, :webhook_url)",
            DEMO_USER,
        )
        conn.commit()
    finally:
        conn.close()


def get_user_by_email(email: str) -> sqlite3.Row | None:
    conn = get_connection()
    try:
        return conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    finally:
        conn.close()


def get_user_by_id(user_id: int) -> sqlite3.Row | None:
    conn = get_connection()
    try:
        return conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    finally:
        conn.close()


def update_webhook_url(user_id: int, webhook_url: str) -> None:
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE users SET webhook_url = ? WHERE id = ?", (webhook_url, user_id)
        )
        conn.commit()
    finally:
        conn.close()


def reset_db() -> None:
    # The webhook URL (settings/webhook) is the only thing a visitor can
    # actually mutate in this lab, so wipe the table -- including the
    # autoincrement counter, so the demo user comes back with the same
    # id=1 it started with -- and reseed it fresh.
    conn = get_connection()
    try:
        conn.execute("DELETE FROM users")
        conn.execute("DELETE FROM sqlite_sequence WHERE name = 'users'")
        conn.commit()
    finally:
        conn.close()
    init_db()
