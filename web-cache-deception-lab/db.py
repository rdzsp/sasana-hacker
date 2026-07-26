import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "datain.db"))

# Victim registered first (id 1), attacker second (id 2) — same
# incrementing-ID convention as the other labs. This lab's own SQLite
# database, entirely separate from every other lab's.
SEED_USERS = [
    {"id": 1, "username": "wulan", "password": "wulan123", "full_name": "Wulan Anggraini", "email": "wulan.anggraini@mailinator.com", "phone": "0812-3344-5566", "address": "Jl. Cendana No. 14, Yogyakarta"},
    {"id": 2, "username": "doni", "password": "doni123", "full_name": "Doni Saputra", "email": "doni.saputra@mailinator.com", "phone": "0857-2233-4455", "address": "Jl. Merpati No. 9, Bandung"},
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
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            address TEXT NOT NULL
        )"""
    )
    for user in SEED_USERS:
        conn.execute(
            "INSERT OR IGNORE INTO users (id, username, password, full_name, email, phone, address) "
            "VALUES (:id, :username, :password, :full_name, :email, :phone, :address)",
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
