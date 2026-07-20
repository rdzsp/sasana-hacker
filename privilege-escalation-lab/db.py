import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "naikin.db"))

# role 2 = regular employee, role 1 = admin (HR). Citra is the only
# account whose password is ever shown to the trainee — she's the
# reference "regular" account, logged into to see what a normal
# registration looks like before attacking /api/register directly.
# hr_admin exists purely to establish that admin accounts are a normal,
# pre-existing part of this system — its password is never revealed
# anywhere in the app, since the whole point of the lab is that the
# trainee doesn't need it.
SEED_USERS = [
    {"id": 1, "username": "citra", "password": "citra123", "email": "citra.wulandari@naikin.co.id", "full_name": "Citra Wulandari", "role": 2},
    {"id": 2, "username": "hr_admin", "password": "Naikin-HR-2026!Rahasia", "email": "hr.admin@naikin.co.id", "full_name": "Wulan Setiawati", "role": 1},
]

# Fixed HR master data, entirely separate from portal login accounts —
# this is what a freshly self-promoted "admin" account gets to see. Never
# mutated, so reset() doesn't need to touch it.
EMPLOYEES = [
    {"nik": "3273010101990001", "full_name": "Siti Aminah", "department": "Finance", "position": "Staff Akuntansi", "salary": "Rp 8.500.000", "bank_account": "BCA 1234567890", "phone": "0812-1111-2222", "address": "Jl. Merdeka No. 10, Bandung"},
    {"nik": "3171020202880002", "full_name": "Budi Santoso", "department": "Engineering", "position": "Backend Engineer", "salary": "Rp 14.200.000", "bank_account": "Mandiri 9988776655", "phone": "0813-2222-3333", "address": "Jl. Sudirman No. 88, Jakarta Selatan"},
    {"nik": "3374030303920003", "full_name": "Wulan Setiawati", "department": "Human Resources", "position": "HR Manager", "salary": "Rp 16.750.000", "bank_account": "BNI 5566778899", "phone": "0821-3333-4444", "address": "Jl. Pandanaran No. 40, Semarang"},
    {"nik": "3578040404950004", "full_name": "Rendra Wijaya", "department": "Sales", "position": "Sales Executive", "salary": "Rp 9.800.000", "bank_account": "BCA 2233445566", "phone": "0857-4444-5555", "address": "Jl. Basuki Rahmat No. 21, Surabaya"},
    {"nik": "3211050505930005", "full_name": "Dewi Lestari", "department": "Legal", "position": "Legal Officer", "salary": "Rp 11.400.000", "bank_account": "BRI 6677889900", "phone": "0878-5555-6666", "address": "Jl. Ahmad Yani No. 12, Bogor"},
    {"nik": "3175060606910006", "full_name": "Fajar Nugroho", "department": "Engineering", "position": "DevOps Engineer", "salary": "Rp 15.600.000", "bank_account": "Mandiri 1122334455", "phone": "0895-6666-7777", "address": "Jl. Gatot Subroto No. 5, Jakarta Selatan"},
]


def get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _insert_seed_user(conn: sqlite3.Connection, user: dict) -> None:
    conn.execute(
        "INSERT OR IGNORE INTO users (id, username, password, email, full_name, role) "
        "VALUES (:id, :username, :password, :email, :full_name, :role)",
        user,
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
            role INTEGER NOT NULL DEFAULT 2
        )"""
    )
    for user in SEED_USERS:
        _insert_seed_user(conn, user)
    conn.commit()
    conn.close()


def reset_db() -> None:
    # Wipes every account created through /api/register during the lab
    # (including any self-promoted "admin" accounts) and restores exactly
    # the two seed accounts above.
    conn = get_connection()
    seed_ids = tuple(u["id"] for u in SEED_USERS)
    conn.execute(f"DELETE FROM users WHERE id NOT IN ({','.join('?' * len(seed_ids))})", seed_ids)
    for user in SEED_USERS:
        _insert_seed_user(conn, user)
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


def create_user(full_name: str, email: str, username: str, password: str, role: int) -> None:
    conn = get_connection()
    conn.execute(
        "INSERT INTO users (username, password, email, full_name, role) VALUES (?, ?, ?, ?, ?)",
        (username, password, email, full_name, role),
    )
    conn.commit()
    conn.close()


def list_users() -> list[sqlite3.Row]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM users ORDER BY id").fetchall()
    conn.close()
    return rows
