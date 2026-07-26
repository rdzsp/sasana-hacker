import os
import sqlite3
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "pulihin.db"))

# The one account whose password can be reset through the vulnerable
# flow — its email is the "victim" the attacker already knows, same as
# how a real attacker usually already knows (or can guess/harvest) the
# target's email address before ever touching the reset flow itself.
SEED_USERS = [
    {"id": 1, "username": "raihan", "email": "raihan.pratama@mailinator.com", "password": "raihan123", "full_name": "Raihan Pratama"},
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
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS reset_tokens (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL,
            created_at REAL NOT NULL
        )"""
    )
    # Single-row config table (id is always 1) — SMTP credentials
    # entered on the Settings page, e.g. a Mailtrap sandbox inbox's
    # host/port/username/password, so /forgot-password below can send a
    # real, inspectable email instead of just printing a link to a log.
    conn.execute(
        """CREATE TABLE IF NOT EXISTS smtp_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            host TEXT NOT NULL DEFAULT '',
            port INTEGER NOT NULL DEFAULT 587,
            username TEXT NOT NULL DEFAULT '',
            password TEXT NOT NULL DEFAULT '',
            from_email TEXT NOT NULL DEFAULT 'noreply@pulihin.id',
            from_name TEXT NOT NULL DEFAULT 'Pulihin',
            use_tls INTEGER NOT NULL DEFAULT 1
        )"""
    )
    for user in SEED_USERS:
        conn.execute(
            "INSERT OR IGNORE INTO users (id, username, email, password, full_name) "
            "VALUES (:id, :username, :email, :password, :full_name)",
            user,
        )
    conn.execute("INSERT OR IGNORE INTO smtp_settings (id) VALUES (1)")
    conn.commit()
    conn.close()


def get_user_by_id(user_id: int) -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return row


def get_user_by_username(username: str) -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return row


def get_user_by_email(email: str) -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return row


def update_password(user_id: int, new_password: str) -> None:
    conn = get_connection()
    conn.execute("UPDATE users SET password = ? WHERE id = ?", (new_password, user_id))
    conn.commit()
    conn.close()


def create_reset_token(user_id: int, token: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO reset_tokens (user_id, token, created_at) VALUES (?, ?, ?)",
        (user_id, token, time.time()),
    )
    conn.commit()
    conn.close()


def get_reset_token(token: str) -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM reset_tokens WHERE token = ?", (token,)).fetchone()
    conn.close()
    return row


def delete_reset_token(token: str) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM reset_tokens WHERE token = ?", (token,))
    conn.commit()
    conn.close()


def clear_reset_tokens() -> None:
    conn = get_connection()
    conn.execute("DELETE FROM reset_tokens")
    conn.commit()
    conn.close()


def get_smtp_settings() -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM smtp_settings WHERE id = 1").fetchone()
    conn.close()
    return row


def save_smtp_settings(host: str, port: str, username: str, password: str, from_email: str, from_name: str, use_tls: bool) -> None:
    conn = get_connection()
    conn.execute(
        """UPDATE smtp_settings SET
            host = ?, port = ?, username = ?, password = ?,
            from_email = ?, from_name = ?, use_tls = ?
           WHERE id = 1""",
        (host, int(port), username, password, from_email, from_name, 1 if use_tls else 0),
    )
    conn.commit()
    conn.close()
