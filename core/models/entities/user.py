from dataclasses import dataclass


@dataclass
class User:
    username: str
    password_hash: str
    salt: str
    token: str | None = None
    id: int | None = None
