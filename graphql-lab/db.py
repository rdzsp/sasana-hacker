import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "slipin.db"))

# This lab's own SQLite database, entirely separate from every other
# lab's. A small company roster — enough employees that walking
# employeeId 1..5 through the GraphQL API tells a real story, ending
# with the CEO's salary at id 4.
SEED_EMPLOYEES = [
    {"id": 1, "username": "rina.hr", "password": "rina123", "full_name": "Rina Wulandari", "department": "Human Resources", "position": "HR Staff", "base_salary": 8000000, "allowance": 1500000, "bank_account": "BCA 1234567890"},
    {"id": 2, "username": "budi.dev", "password": "budi123", "full_name": "Budi Santoso", "department": "Engineering", "position": "Software Engineer", "base_salary": 12000000, "allowance": 2000000, "bank_account": "BCA 2233445566"},
    {"id": 3, "username": "siti.fin", "password": "siti123", "full_name": "Siti Amelia", "department": "Finance", "position": "Finance Officer", "base_salary": 9500000, "allowance": 1200000, "bank_account": "Mandiri 3344556677"},
    {"id": 4, "username": "andi.ceo", "password": "andi123", "full_name": "Andi Prasetyo", "department": "Executive", "position": "Chief Executive Officer", "base_salary": 45000000, "allowance": 15000000, "bank_account": "BCA 9988776655"},
    {"id": 5, "username": "maya.mkt", "password": "maya123", "full_name": "Maya Kusuma", "department": "Marketing", "position": "Marketing Manager", "base_salary": 14000000, "allowance": 3000000, "bank_account": "Mandiri 5566778899"},
]


def get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    conn.execute(
        """CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            department TEXT NOT NULL,
            position TEXT NOT NULL,
            base_salary INTEGER NOT NULL,
            allowance INTEGER NOT NULL,
            bank_account TEXT NOT NULL
        )"""
    )
    for emp in SEED_EMPLOYEES:
        conn.execute(
            "INSERT OR IGNORE INTO employees "
            "(id, username, password, full_name, department, position, base_salary, allowance, bank_account) "
            "VALUES (:id, :username, :password, :full_name, :department, :position, :base_salary, :allowance, :bank_account)",
            emp,
        )
    conn.commit()
    conn.close()


def get_employee_by_username(username: str) -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM employees WHERE username = ?", (username,)).fetchone()
    conn.close()
    return row


def get_employee_by_id(employee_id) -> sqlite3.Row | None:
    try:
        employee_id = int(employee_id)
    except (TypeError, ValueError):
        return None
    conn = get_connection()
    row = conn.execute("SELECT * FROM employees WHERE id = ?", (employee_id,)).fetchone()
    conn.close()
    return row
