import os
import sqlite3
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "lokerin.db"))

# role is either "job_seeker" or "company". ptteknus is the only account
# meant to ever post jobs; farah is the attacker persona — a perfectly
# ordinary job seeker account with no special privileges, used to prove
# that /jobs (POST) doesn't actually check that.
SEED_USERS = [
    {"id": 1, "username": "ptteknus", "password": "ptteknus123", "email": "hr@ptteknus.co.id", "full_name": "Rangga Saputra", "role": "company", "company_name": "PT Teknologi Nusantara"},
    {"id": 2, "username": "farah", "password": "farah123", "email": "farah.amelia@mailinator.com", "full_name": "Farah Amelia", "role": "job_seeker", "company_name": None},
]

SEED_JOBS = [
    {"id": 1, "company_id": 1, "company_name": "PT Teknologi Nusantara", "title": "Backend Engineer (Golang)", "description": "Membangun dan memelihara layanan backend untuk platform e-commerce kami. Pengalaman dengan Go dan PostgreSQL jadi nilai plus.", "location": "Jakarta Selatan (Hybrid)", "salary_range": "Rp 12.000.000 - Rp 18.000.000", "employment_type": "Full-time"},
    {"id": 2, "company_id": 1, "company_name": "PT Teknologi Nusantara", "title": "UI/UX Designer", "description": "Merancang pengalaman pengguna untuk aplikasi mobile dan web kami, mulai dari riset sampai hi-fi prototype.", "location": "Bandung (Remote)", "salary_range": "Rp 9.000.000 - Rp 13.000.000", "employment_type": "Full-time"},
    {"id": 3, "company_id": 1, "company_name": "PT Teknologi Nusantara", "title": "Data Analyst Intern", "description": "Membantu tim data menyiapkan laporan mingguan dan dashboard internal. Cocok untuk mahasiswa tingkat akhir.", "location": "Jakarta Selatan", "salary_range": "Rp 3.500.000", "employment_type": "Internship"},
]


def get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _insert_seed_user(conn: sqlite3.Connection, user: dict) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO users (id, username, password, email, full_name, role, company_name) "
        "VALUES (:id, :username, :password, :email, :full_name, :role, :company_name)",
        user,
    )


def _insert_seed_job(conn: sqlite3.Connection, job: dict) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO jobs (id, company_id, company_name, title, description, location, salary_range, employment_type, posted_at) "
        "VALUES (:id, :company_id, :company_name, :title, :description, :location, :salary_range, :employment_type, :posted_at)",
        {**job, "posted_at": "2026-06-01T09:00:00Z"},
    )


def init_db() -> None:
    conn = get_connection()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT NOT NULL,
            full_name TEXT NOT NULL,
            role TEXT NOT NULL,
            company_name TEXT
        )"""
    )
    conn.execute(
        """CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY,
            company_id INTEGER NOT NULL,
            company_name TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            location TEXT NOT NULL,
            salary_range TEXT NOT NULL,
            employment_type TEXT NOT NULL,
            posted_at TEXT NOT NULL
        )"""
    )
    for user in SEED_USERS:
        _insert_seed_user(conn, user)

    already_seeded = conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] > 0
    if not already_seeded:
        for job in SEED_JOBS:
            _insert_seed_job(conn, job)

    conn.commit()
    conn.close()


def reset_db() -> None:
    # Deletes every job created through POST /jobs during the lab
    # (including any a job_seeker account managed to create) and every
    # account created after the two seeds, restoring exactly the
    # baseline above.
    conn = get_connection()
    seed_user_ids = tuple(u["id"] for u in SEED_USERS)
    seed_job_ids = tuple(j["id"] for j in SEED_JOBS)
    conn.execute(f"DELETE FROM users WHERE id NOT IN ({','.join('?' * len(seed_user_ids))})", seed_user_ids)
    conn.execute(f"DELETE FROM jobs WHERE id NOT IN ({','.join('?' * len(seed_job_ids))})", seed_job_ids)
    for user in SEED_USERS:
        _insert_seed_user(conn, user)
    for job in SEED_JOBS:
        _insert_seed_job(conn, job)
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


def create_user(full_name: str, email: str, username: str, password: str, role: str, company_name: str | None) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO users (username, password, email, full_name, role, company_name) VALUES (?, ?, ?, ?, ?, ?)",
        (username, password, email, full_name, role, company_name),
    )
    conn.commit()
    conn.close()


def list_jobs() -> list[sqlite3.Row]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM jobs ORDER BY id DESC").fetchall()
    conn.close()
    return rows


def create_job(company_id: int, company_name: str, title: str, description: str, location: str, salary_range: str, employment_type: str) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO jobs (company_id, company_name, title, description, location, salary_range, employment_type, posted_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (company_id, company_name, title, description, location, salary_range, employment_type, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()
