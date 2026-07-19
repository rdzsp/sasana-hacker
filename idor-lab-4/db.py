import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "aturin.db"))

# Victim registered first (id 1), attacker second (id 2) — same
# incrementing-ID convention as the other IDOR labs.
USERS = [
    {"id": 1, "username": "lestari", "password": "lestari123", "full_name": "Lestari Handayani"},
    {"id": 2, "username": "bagas", "password": "bagas123", "full_name": "Bagas Wirawan"},
]

# Both accounts already have two addresses each — same shared,
# predictable id sequence (1-4) as Ubahin. reset() restores exactly
# this, discarding any edit/delete a trainee made through either API
# version.
SEED_ADDRESSES = [
    {"id": 1, "user_id": 1, "label": "Rumah", "full_address": "Jl. Merpati No. 4", "city": "Semarang", "postal_code": "50241"},
    {"id": 2, "user_id": 1, "label": "Kantor", "full_address": "Jl. Pandanaran No. 66", "city": "Semarang", "postal_code": "50134"},
    {"id": 3, "user_id": 2, "label": "Rumah", "full_address": "Jl. Kaliurang No. 12", "city": "Sleman", "postal_code": "55581"},
    {"id": 4, "user_id": 2, "label": "Kantor", "full_address": "Jl. Solo No. 88", "city": "Sleman", "postal_code": "55281"},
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
            id INTEGER PRIMARY KEY,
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
        "INSERT INTO addresses (id, user_id, label, full_address, city, postal_code) "
        "VALUES (:id, :user_id, :label, :full_address, :city, :postal_code)",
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


def get_address(address_id: int) -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM addresses WHERE id = ?", (address_id,)).fetchone()
    conn.close()
    return row


def update_address(address_id: int, label: str, full_address: str, city: str, postal_code: str) -> None:
    conn = get_connection()
    conn.execute(
        "UPDATE addresses SET label = ?, full_address = ?, city = ?, postal_code = ? WHERE id = ?",
        (label, full_address, city, postal_code, address_id),
    )
    conn.commit()
    conn.close()


def delete_address(address_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM addresses WHERE id = ?", (address_id,))
    conn.commit()
    conn.close()
