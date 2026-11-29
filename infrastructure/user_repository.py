import os
from abc import ABC, abstractmethod

import psycopg

from core.models.entities.user import User


class UserRepository(ABC):

    @abstractmethod
    def save(self, user: User) -> User:
        ...

    @abstractmethod
    def find_by_username(self, username: str) -> User | None:
        ...

    @abstractmethod
    def find_by_token(self, token: str) -> User | None:
        ...

    @abstractmethod
    def update_token(self, user_id: int, token: str) -> None:
        ...


class PostgresUserRepository(UserRepository):

    _CREATE_TABLE = """
        CREATE TABLE IF NOT EXISTS users (
            id            SERIAL      PRIMARY KEY,
            username      VARCHAR(30) NOT NULL UNIQUE,
            password_hash VARCHAR(64) NOT NULL,
            salt          VARCHAR(32) NOT NULL,
            token         VARCHAR(64),
            created_at    TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """

    def __init__(self, dsn: str | None = None):
        self._dsn = dsn or os.environ["DATABASE_URL"]
        self._create_table()

    def _connect(self) -> psycopg.Connection:
        return psycopg.connect(self._dsn)

    def _create_table(self) -> None:
        with self._connect() as conn:
            conn.execute(self._CREATE_TABLE)

    @staticmethod
    def _to_user(row) -> User:
        return User(
            id=row[0],
            username=row[1],
            password_hash=row[2],
            salt=row[3],
            token=row[4],
        )

    def save(self, user: User) -> User:
        with self._connect() as conn:
            row = conn.execute(
                """
                INSERT INTO users (username, password_hash, salt, token)
                VALUES (%s, %s, %s, %s)
                RETURNING id
                """,
                (user.username, user.password_hash, user.salt, user.token),
            ).fetchone()
        user.id = row[0]
        return user

    def find_by_username(self, username: str) -> User | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, username, password_hash, salt, token FROM users WHERE username = %s",
                (username,),
            ).fetchone()
        if row is None:
            return None
        return self._to_user(row)

    def find_by_token(self, token: str) -> User | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT id, username, password_hash, salt, token FROM users WHERE token = %s",
                (token,),
            ).fetchone()
        if row is None:
            return None
        return self._to_user(row)

    def update_token(self, user_id: int, token: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE users SET token = %s WHERE id = %s", (token, user_id))
