import sqlite3
from pathlib import Path
from datetime import datetime
from bibli import *


class DBHandler:
    def __init__(self):
        self.db_path = Path("dataset.db")
        self.init_db()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS patients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id TEXT,
                    age INTEGER,
                    diagnosis TEXT
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS notes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def add_note(self, content: str):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO notes (content, created_at) VALUES (?, ?)",
                (content, timestamp),
            )

    def get_all_notes(self):
        with self._connect() as conn:
            cursor = conn.execute(
                "SELECT id, content, created_at FROM notes ORDER BY id DESC"
            )
            return cursor.fetchall()


    def delete_note(self, note_id: int):
        with sqlite3.connect(self.db_path) as conn:  # Ret self.db_path til det samme som i add_note
            cursor = conn.cursor()
            cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            conn.commit()