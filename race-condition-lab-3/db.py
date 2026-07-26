import os
import sqlite3
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "ikutin.db"))

# Attacker registered first (id 1), victim second (id 2) — doesn't
# matter for this lab which order they're in, since the exploit is
# entirely about attacker's OWN follow relationship toward victim, never
# about reading or writing anything that belongs to a third party.
SEED_USERS = [
    {"id": 1, "username": "raka", "password": "raka123", "full_name": "Raka Wijaya", "bio": "Software engineer, suka ngoprek di waktu luang."},
    {"id": 2, "username": "salsa", "password": "salsa123", "full_name": "Salsa Amelia", "bio": "Content creator & foodie. Suka review makanan enak di Jakarta."},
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
            full_name TEXT NOT NULL,
            bio TEXT NOT NULL,
            followers_count INTEGER NOT NULL DEFAULT 0
        )"""
    )
    # Intentionally missing a UNIQUE constraint on
    # (follower_id, following_id) — a real "you can only follow someone
    # once" rule would normally be enforced right here at the database
    # level, which combined with an atomic INSERT ... ON CONFLICT DO
    # NOTHING would make the race in app.py's follow() harmless no
    # matter how many requests arrive at once. Its absence is part of
    # what this lab is teaching: the application code alone was trusted
    # to enforce a uniqueness rule the schema itself never guarantees.
    conn.execute(
        """CREATE TABLE IF NOT EXISTS follows (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            follower_id INTEGER NOT NULL,
            following_id INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )"""
    )
    for user in SEED_USERS:
        conn.execute(
            "INSERT OR IGNORE INTO users (id, username, password, full_name, bio) "
            "VALUES (:id, :username, :password, :full_name, :bio)",
            user,
        )
    conn.commit()
    conn.close()


def get_user_by_username(username: str) -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()
    return row


def get_user_by_id(user_id: int) -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return row


def list_other_users(exclude_id: int) -> list[sqlite3.Row]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM users WHERE id != ? ORDER BY id", (exclude_id,)).fetchall()
    conn.close()
    return rows


def is_following(follower_id: int, following_id: int) -> bool:
    conn = get_connection()
    row = conn.execute(
        "SELECT 1 FROM follows WHERE follower_id = ? AND following_id = ? LIMIT 1",
        (follower_id, following_id),
    ).fetchone()
    conn.close()
    return row is not None


def insert_follow(follower_id: int, following_id: int) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO follows (follower_id, following_id, created_at) VALUES (?, ?, ?)",
        (follower_id, following_id, datetime.now().isoformat()),
    )
    conn.execute(
        "UPDATE users SET followers_count = followers_count + 1 WHERE id = ?",
        (following_id,),
    )
    conn.commit()
    conn.close()


def delete_one_follow(follower_id: int, following_id: int) -> None:
    conn = get_connection()
    conn.execute(
        "DELETE FROM follows WHERE id = ("
        "  SELECT id FROM follows WHERE follower_id = ? AND following_id = ? LIMIT 1"
        ")",
        (follower_id, following_id),
    )
    conn.execute(
        "UPDATE users SET followers_count = followers_count - 1 WHERE id = ?",
        (following_id,),
    )
    conn.commit()
    conn.close()


def count_follow_rows(follower_id: int, following_id: int) -> int:
    conn = get_connection()
    row = conn.execute(
        "SELECT COUNT(*) AS c FROM follows WHERE follower_id = ? AND following_id = ?",
        (follower_id, following_id),
    ).fetchone()
    conn.close()
    return row["c"]


def reset_db() -> None:
    conn = get_connection()
    conn.execute("DELETE FROM follows")
    for user in SEED_USERS:
        conn.execute("UPDATE users SET followers_count = 0 WHERE id = ?", (user["id"],))
    conn.commit()
    conn.close()
