import sqlite3
from contextlib import contextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DB_FILE = BASE_DIR / "data" / "stafftrack.db"

class DBManager:
    _conn = None

    @classmethod
    def get_connection(cls):
        if cls._conn is None:
            cls._conn = sqlite3.connect(DB_FILE)
            cls._conn.execute("PRAGMA foreign_keys = ON;")
            cls._conn.create_function("casefold", 1, str.casefold, deterministic=True)
        return cls._conn

    @classmethod
    @contextmanager
    def write_transaction(cls):
        conn = cls.get_connection()
        with conn:
            conn.execute("BEGIN IMMEDIATE")
            yield

    @classmethod
    def close_connection(cls):
        if cls._conn is not None:
            cls._conn.close()
            cls._conn = None

def get_connection():
    return DBManager.get_connection()