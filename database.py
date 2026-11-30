import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("echomemory.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                memory_date TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

def row_to_dict(row):
    return dict(row) if row else None

def add_memory(title, content, memory_date):
    with get_connection() as conn:
        conn.execute("INSERT INTO memories (title, content, memory_date) VALUES (?, ?, ?)",
                     (title, content, memory_date))

def get_all_memories(limit=None):
    with get_connection() as conn:
        if limit:
            rows = conn.execute("SELECT * FROM memories ORDER BY memory_date DESC, id DESC LIMIT ?", (limit,)).fetchall()
        else:
            rows = conn.execute("SELECT * FROM memories ORDER BY memory_date DESC, id DESC").fetchall()
    return [dict(row) for row in rows]

def get_memory(memory_id):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM memories WHERE id = ?", (memory_id,)).fetchone()
    return row_to_dict(row)

def update_memory(memory_id, title, content, memory_date):
    with get_connection() as conn:
        conn.execute("UPDATE memories SET title=?, content=?, memory_date=? WHERE id=?",
                     (title, content, memory_date, memory_id))

def delete_memory(memory_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM memories WHERE id=?", (memory_id,))
