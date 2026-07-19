import os
import sqlite3

DB_PATH = os.environ.get("SQLITE_DB_PATH", "verifin.db")

# Users 1-5 model pre-existing production accounts: real people who already
# went through KTP verification before this trainee ever touched the app.
# Their passwords are never disclosed anywhere in the lab -- the whole point
# of the vulnerability under test is reaching their documents *without* ever
# needing to log in as them. Only user 6 is the account the trainee is
# actually handed credentials for.
# ktp_filename_safe values are fixed UUIDs matching the real seed photos
# checked into uploads/ktp-safe/ (see the /labs-safe/... twin's serve
# route) -- the safe lab's own baseline of "already verified" users, so a
# trainee can compare the same enumeration attack against both versions.
SEED_USERS = [
    {
        "id": 1,
        "username": "ayu.lestari",
        "password": "9f2ad1c7e0",
        "full_name": "Ayu Lestari",
        "nik": "3175014503880001",
        "phone": "081234560001",
        "ktp_filename": "ktp-userid-1.jpg",
        "ktp_filename_safe": "42b4c3f1ce774d29b97c483a13ff53cb.jpg",
    },
    {
        "id": 2,
        "username": "bagus.prasetyo",
        "password": "7bd410a2f3",
        "full_name": "Bagus Prasetyo",
        "nik": "3273021207910002",
        "phone": "081234560002",
        "ktp_filename": None,
        "ktp_filename_safe": None,
    },
    {
        "id": 3,
        "username": "citra.ramadhani",
        "password": "51ffcaa908",
        "full_name": "Citra Ramadhani",
        "nik": "3204124712890003",
        "phone": "081234560003",
        "ktp_filename": "ktp-userid-3.jpg",
        "ktp_filename_safe": "3604d9133d4f4e1bb7067b21ea9ccdb0.jpg",
    },
    {
        "id": 4,
        "username": "dimas.nugroho",
        "password": "e63a7db211",
        "full_name": "Dimas Nugroho",
        "nik": "3578030809930004",
        "phone": "081234560004",
        "ktp_filename": None,
        "ktp_filename_safe": None,
    },
    {
        "id": 5,
        "username": "elok.wulandari",
        "password": "0c9e5f4d62",
        "full_name": "Elok Wulandari",
        "nik": "3671056211870005",
        "phone": "081234560005",
        "ktp_filename": "ktp-userid-5.jpg",
        "ktp_filename_safe": "a1bce8c0b29749b99df6c2501f3e14be.jpg",
    },
    {
        "id": 6,
        "username": "farid.hidayat",
        "password": "farid123",
        "full_name": "Farid Hidayat",
        "nik": "3175011503920006",
        "phone": "081234560006",
        "ktp_filename": None,
        "ktp_filename_safe": None,
    },
]

# The only account this lab's login page actually advertises to a trainee.
DEMO_USER_ID = 6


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
                id INTEGER PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT NOT NULL,
                nik TEXT NOT NULL,
                phone TEXT NOT NULL,
                ktp_filename TEXT,
                ktp_filename_safe TEXT
            )
            """
        )
        for user in SEED_USERS:
            conn.execute(
                "INSERT OR IGNORE INTO users "
                "(id, username, password, full_name, nik, phone, ktp_filename, ktp_filename_safe) "
                "VALUES (:id, :username, :password, :full_name, :nik, :phone, :ktp_filename, :ktp_filename_safe)",
                user,
            )
        conn.commit()
    finally:
        conn.close()


def get_user_by_username(username: str) -> sqlite3.Row | None:
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()
    finally:
        conn.close()


def get_user_by_id(user_id: int) -> sqlite3.Row | None:
    conn = get_connection()
    try:
        return conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    finally:
        conn.close()


def set_ktp_filename(user_id: int, filename: str | None) -> None:
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE users SET ktp_filename = ? WHERE id = ?", (filename, user_id)
        )
        conn.commit()
    finally:
        conn.close()


def set_ktp_filename_safe(user_id: int, filename: str | None) -> None:
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE users SET ktp_filename_safe = ? WHERE id = ?", (filename, user_id)
        )
        conn.commit()
    finally:
        conn.close()


def reset_demo_user() -> None:
    # Only the demo account (id 6) is ever mutated by a trainee -- accounts
    # 1-5 are the lab's fixed "already verified" baseline (on both the
    # vulnerable and safe sides) and are left untouched so the scenario
    # replays identically after a reset.
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE users SET ktp_filename = NULL, ktp_filename_safe = NULL WHERE id = ?",
            (DEMO_USER_ID,),
        )
        conn.commit()
    finally:
        conn.close()
