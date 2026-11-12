# model/db_handler.py
import sqlite3
from pathlib import Path


class DBHandler:
    def __init__(self):
        self.db_path = Path("data/patients.db")
        self.init_db()

    def init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id TEXT,
                age INTEGER,
                diagnosis TEXT
            )
        """)

        conn.commit()
        conn.close()