import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "alamatin.db"))

# Victim registered first (id 1), attacker second (id 2) — same
# incrementing-ID convention as Tagihin (idor-lab).
USERS = [
    {"id": 1, "username": "wulan", "password": "wulan123", "full_name": "Wulan Setiawati"},
    {"id": 2, "username": "reza", "password": "reza123", "full_name": "Reza Firmansyah"},
]

# The baseline each user starts with — reset() restores exactly this,
# discarding anything a trainee added (or planted into the wrong
# account) during the lab.
SEED_ADDRESSES = [
    {"user_id": 1, "label": "Rumah", "full_address": "Jl. Melati No. 10", "city": "Bandung", "postal_code": "40123"},
    {"user_id": 2, "label": "Rumah", "full_address": "Jl. Anggrek No. 22", "city": "Surabaya", "postal_code": "60234"},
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
        """CREATE TABLE IF NOT EXISTS addresses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            label TEXT NOT NULL,
            full_address TEXT NOT NULL,
            city TEXT NOT NULL,
            postal_code TEXT NOT NULL
        )"""
    )

    for user in USERS:
        conn.execute(
            "INSERT OR IGNORE INTO users (id, username, password, full_name) "
            "VALUES (:id, :username, :password, :full_name)",
            user,
        )

    already_seeded = conn.execute("SELECT COUNT(*) FROM addresses").fetchone()[0] > 0
    if not already_seeded:
        for addr in SEED_ADDRESSES:
            _insert_address(conn, addr)

    conn.commit()
    conn.close()


def _insert_address(conn: sqlite3.Connection, addr: dict) -> None:
    conn.execute(
        "INSERT INTO addresses (user_id, label, full_address, city, postal_code) "
        "VALUES (:user_id, :label, :full_address, :city, :postal_code)",
        addr,
    )


def reset_db() -> None:
    conn = get_connection()
    conn.execute("DELETE FROM addresses")
    for addr in SEED_ADDRESSES:
        _insert_address(conn, addr)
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


def list_addresses_for_user(user_id: int) -> list[sqlite3.Row]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM addresses WHERE user_id = ? ORDER BY id", (user_id,)
    ).fetchall()
    conn.close()
    return rows


def add_address(user_id: int, label: str, full_address: str, city: str, postal_code: str) -> None:
    conn = get_connection()
    _insert_address(
        conn,
        {
            "user_id": user_id,
            "label": label,
            "full_address": full_address,
            "city": city,
            "postal_code": postal_code,
        },
    )
    conn.commit()
    conn.close()
