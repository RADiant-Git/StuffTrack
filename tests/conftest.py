import sys
import pytest
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "src"))

from repositories import base
from repositories.base import DBManager

SCHEMA_FILE = BASE_DIR / "data" / "schema.sql"


@pytest.fixture(autouse=True)
def setup_test_db(monkeypatch):
    monkeypatch.setattr(base, "DB_FILE", ":memory:")
    try:
        conn = DBManager.get_connection()
        conn.executescript(SCHEMA_FILE.read_text(encoding="utf-8"))
        yield conn
    finally:
        DBManager.close_connection()