import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "sertifikatin.db"))

# Users 1-3 are graduates whose names appear on the public testimonial page
# (name + course only, no email/participant number, no download link) —
# their certificate filenames are never linked anywhere, only guessable by
# slugifying the name shown there. Only user 4 is the account the trainee
# is actually handed credentials for.
USERS = [
    {
        "id": 1,
        "username": "budi.santoso",
        "password": "b8f3a1c9d2",
        "full_name": "Budi Santoso",
        "email": "budi.santoso@mailinator.com",
        "participant_number": "SRT-2024-0031",
        "course_name": "Fundamental Web Development",
        "slug": "budi-santoso",
    },
    {
        "id": 2,
        "username": "siti.marlina",
        "password": "6e2d9b7f14",
        "full_name": "Siti Marlina",
        "email": "siti.marlina@mailinator.com",
        "participant_number": "SRT-2024-0047",
        "course_name": "Digital Marketing Dasar",
        "slug": "siti-marlina",
    },
    {
        "id": 3,
        "username": "agus.setiawan",
        "password": "a4c718fe05",
        "full_name": "Agus Setiawan",
        "email": "agus.setiawan@mailinator.com",
        "participant_number": "SRT-2024-0058",
        "course_name": "Desain Grafis untuk Pemula",
        "slug": "agus-setiawan",
    },
    {
        "id": 4,
        "username": "rina.wijaya",
        "password": "rina123",
        "full_name": "Rina Wijaya",
        "email": "rina.wijaya@mailinator.com",
        "participant_number": "SRT-2024-0064",
        "course_name": "UI/UX Design Essentials",
        "slug": "rina-wijaya",
    },
]

DEMO_USER_ID = 4


def get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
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
                email TEXT NOT NULL,
                participant_number TEXT NOT NULL,
                course_name TEXT NOT NULL,
                slug TEXT UNIQUE NOT NULL
            )
            """
        )
        for user in USERS:
            conn.execute(
                "INSERT OR IGNORE INTO users "
                "(id, username, password, full_name, email, participant_number, course_name, slug) "
                "VALUES (:id, :username, :password, :full_name, :email, :participant_number, :course_name, :slug)",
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


def list_public_graduates() -> list[sqlite3.Row]:
    # Only the three non-demo graduates show up here — the demo account
    # itself isn't a "public testimonial", it's the trainee's own account.
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT full_name, course_name FROM users WHERE id != ? ORDER BY id",
            (DEMO_USER_ID,),
        ).fetchall()
    finally:
        conn.close()
