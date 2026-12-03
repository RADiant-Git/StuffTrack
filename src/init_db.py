import sqlite3

from repositories.base import BASE_DIR, DB_FILE

SCHEMA_FILE = BASE_DIR / "data" / "schema.sql"


def create_database() -> None:
    if DB_FILE.exists():
        return

    sql_script = SCHEMA_FILE.read_text(encoding="utf-8")
    conn = sqlite3.connect(DB_FILE)
    try:
        conn.executescript(sql_script)
    finally:
        conn.close()


if __name__ == "__main__":
    create_database()
