import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "notain.db"))

DEMO_USER = {
    "username": "dedi.pratama",
    "password": "dedi123",
    "full_name": "Dedi Pratama",
    "company_name": "Pratama Studio",
}

# The invoice list page only ever shows a masked NPWP (client tax ID) — the
# full number is only meant to be visible on the invoice PDF itself, which
# a legitimate download link points to one file at a time. A raw dump of
# this table (reachable only via the traversal bug, not through any link
# the app renders) hands over every client's full NPWP in one shot instead.
INVOICES = [
    {
        "invoice_number": "INV-2024-0091",
        "client_name": "PT Cahaya Nusantara",
        "client_npwp": "01.234.567.8-901.000",
        "amount": 4500000,
        "issued_date": "2024-11-02",
        "filename": "invoice-2024-0091.pdf",
    },
    {
        "invoice_number": "INV-2024-0102",
        "client_name": "CV Berkah Jaya",
        "client_npwp": "02.345.678.9-012.000",
        "amount": 7800000,
        "issued_date": "2024-11-15",
        "filename": "invoice-2024-0102.pdf",
    },
    {
        "invoice_number": "INV-2024-0118",
        "client_name": "Toko Makmur Sentosa",
        "client_npwp": "03.456.789.0-123.000",
        "amount": 1250000,
        "issued_date": "2024-12-01",
        "filename": "invoice-2024-0118.pdf",
    },
    {
        "invoice_number": "INV-2024-0125",
        "client_name": "PT Digital Kreasi",
        "client_npwp": "04.567.890.1-234.000",
        "amount": 12300000,
        "issued_date": "2024-12-10",
        "filename": "invoice-2024-0125.pdf",
    },
]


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
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT NOT NULL,
                company_name TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_number TEXT UNIQUE NOT NULL,
                client_name TEXT NOT NULL,
                client_npwp TEXT NOT NULL,
                amount INTEGER NOT NULL,
                issued_date TEXT NOT NULL,
                filename TEXT NOT NULL
            )
            """
        )
        conn.execute(
            "INSERT OR IGNORE INTO users (username, password, full_name, company_name) "
            "VALUES (:username, :password, :full_name, :company_name)",
            DEMO_USER,
        )
        for invoice in INVOICES:
            conn.execute(
                "INSERT OR IGNORE INTO invoices "
                "(invoice_number, client_name, client_npwp, amount, issued_date, filename) "
                "VALUES (:invoice_number, :client_name, :client_npwp, :amount, :issued_date, :filename)",
                invoice,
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


def list_invoices() -> list[sqlite3.Row]:
    conn = get_connection()
    try:
        return conn.execute(
            "SELECT * FROM invoices ORDER BY issued_date"
        ).fetchall()
    finally:
        conn.close()
