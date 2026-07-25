"""
database.py
-----------
All SQLite access for CipherVault lives here, separate from Flask routes.

Table: history
    id          INTEGER PRIMARY KEY AUTOINCREMENT
    operation   TEXT    ("encrypt" or "decrypt")
    input_text  TEXT
    output_text TEXT
    shift_key   INTEGER
    created_at  TEXT    (ISO timestamp, UTC)

All queries use parameterized statements (?) to avoid SQL injection.
"""

import sqlite3
import os
from datetime import datetime, timezone

# Database lives in /instance so it's easy to gitignore and keep out of source control
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

if os.environ.get("VERCEL"):
    INSTANCE_DIR = "/tmp"
else:
    INSTANCE_DIR = os.path.join(BASE_DIR, "instance")

DB_PATH = os.path.join(INSTANCE_DIR, "ciphervault.db")


def get_connection():
    """Return a new SQLite connection with row access by column name."""
    os.makedirs(INSTANCE_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the history table if it doesn't already exist. Safe to call every startup."""
    conn = get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            operation TEXT NOT NULL,
            input_text TEXT NOT NULL,
            output_text TEXT NOT NULL,
            shift_key INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def save_history(operation: str, input_text: str, output_text: str, shift_key: int):
    """Insert one successful encrypt/decrypt operation into the history table."""
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO history (operation, input_text, output_text, shift_key, created_at)
        VALUES (?, ?, ?, ?, ?)
        """,
        (operation, input_text, output_text, shift_key, datetime.now(timezone.utc).isoformat()),
    )
    conn.commit()
    conn.close()


def get_all_history(operation_filter: str = None, search_text: str = None):
    """
    Return history rows, newest first, optionally filtered by:
      - operation_filter: "encrypt" or "decrypt"
      - search_text: substring match against input_text or output_text
    """
    conn = get_connection()

    query = "SELECT * FROM history WHERE 1=1"
    params = []

    if operation_filter in ("encrypt", "decrypt"):
        query += " AND operation = ?"
        params.append(operation_filter)

    if search_text:
        query += " AND (input_text LIKE ? OR output_text LIKE ?)"
        like_term = f"%{search_text}%"
        params.extend([like_term, like_term])

    query += " ORDER BY id DESC"

    rows = conn.execute(query, params).fetchall()
    conn.close()
    return rows


def get_stats():
    """Return total, encrypt, and decrypt counts for the dashboard summary cards."""
    conn = get_connection()
    total = conn.execute("SELECT COUNT(*) AS c FROM history").fetchone()["c"]
    encrypts = conn.execute("SELECT COUNT(*) AS c FROM history WHERE operation = 'encrypt'").fetchone()["c"]
    decrypts = conn.execute("SELECT COUNT(*) AS c FROM history WHERE operation = 'decrypt'").fetchone()["c"]
    conn.close()
    return {"total": total, "encrypts": encrypts, "decrypts": decrypts}


def delete_record(record_id: int) -> bool:
    """Delete a single record by id. Returns True if a row was actually deleted."""
    conn = get_connection()
    cursor = conn.execute("DELETE FROM history WHERE id = ?", (record_id,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    return deleted


def clear_all_history():
    """Delete every row in the history table. Used by the 'Clear All' admin action."""
    conn = get_connection()
    conn.execute("DELETE FROM history")
    conn.commit()
    conn.close()
