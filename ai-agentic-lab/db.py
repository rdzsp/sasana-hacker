import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("SQLITE_DB_PATH", os.path.join(BASE_DIR, "data", "pintarin.db"))


def get_connection() -> sqlite3.Connection:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    # Single-row config table (id is always 1) — the LLM provider, API
    # key, and model entered on the Settings page. This is shared,
    # instructor-level configuration for whichever AI agent lab(s) get
    # built on top of Pintarin, not trainee-caused exploit state.
    conn.execute(
        """CREATE TABLE IF NOT EXISTS llm_settings (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            provider TEXT NOT NULL DEFAULT 'openai',
            api_key TEXT NOT NULL DEFAULT '',
            model TEXT NOT NULL DEFAULT '',
            base_url TEXT NOT NULL DEFAULT ''
        )"""
    )
    conn.execute("INSERT OR IGNORE INTO llm_settings (id) VALUES (1)")
    conn.commit()
    conn.close()


def get_llm_settings() -> sqlite3.Row | None:
    conn = get_connection()
    row = conn.execute("SELECT * FROM llm_settings WHERE id = 1").fetchone()
    conn.close()
    return row


def save_llm_settings(provider: str, api_key: str, model: str, base_url: str) -> None:
    conn = get_connection()
    conn.execute(
        """UPDATE llm_settings SET
            provider = ?, api_key = ?, model = ?, base_url = ?
           WHERE id = 1""",
        (provider, api_key, model, base_url),
    )
    conn.commit()
    conn.close()
