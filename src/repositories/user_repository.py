from typing import Optional
from models import User
from repositories.base import get_connection

class UserRepository:

    @staticmethod
    def get_export_data() -> list[dict]:
        from repositories.export_helpers import fetch_export_data
        return fetch_export_data('''
            SELECT u.user_id, u.username, u.is_active, u.role_id,
                   r.role_id AS "role.role_id",
                   r.name AS "role.name",
                   r.description AS "role.description"
            FROM Users u
            LEFT JOIN Roles r ON u.role_id = r.role_id
            ORDER BY u.user_id
        ''')

    @staticmethod
    def _map(row) -> User:
        # Маппинг строки
        return User(
            user_id=row[0],
            username=row[1],
            password_hash=row[2],
            is_active=row[3],
            role_id=row[4]
        )

    @staticmethod
    def create(username: str, password_hash: str, role_id: int) -> int:
        # Создание пользователя
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO Users (username, password_hash, is_active, role_id)
            VALUES (?, ?, 1, ?)
        """, (username, password_hash, role_id))
        conn.commit()
        last_id = cur.lastrowid
        return last_id

    @staticmethod
    def get_by_username(username: str) -> Optional[User]:
        # Поиск по логину
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT user_id, username, password_hash, is_active, role_id FROM Users WHERE username = ?", (username,))
        row = cur.fetchone()
        return UserRepository._map(row) if row else None

    @staticmethod
    def get_by_id(user_id: int) -> Optional[User]:
        # Поиск по ID
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT user_id, username, password_hash, is_active, role_id FROM Users WHERE user_id = ?", (user_id,))
        row = cur.fetchone()
        return UserRepository._map(row) if row else None

    @staticmethod
    def update_status(user_id: int, is_active: int) -> bool:
        # Смена статуса
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("UPDATE Users SET is_active = ? WHERE user_id = ?", (is_active, user_id))
        conn.commit()
        changes = cur.rowcount
        return changes > 0

    @staticmethod
    def update_password(user_id: int, new_password_hash: str, *, previous_hash: str | None = None) -> bool:
        conn = get_connection()
        query = "UPDATE Users SET password_hash = ? WHERE user_id = ?"
        params = (new_password_hash, user_id)
        if previous_hash is not None:
            query += " AND password_hash = ? AND is_active = 1"
            params += (previous_hash,)
        with conn:
            cursor = conn.execute(query, params)
        return cursor.rowcount > 0
