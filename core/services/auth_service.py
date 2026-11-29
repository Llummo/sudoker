import hashlib
import secrets

from core.models.entities.user import User
from infrastructure.user_repository import UserRepository


class UsernameTakenError(Exception):
    pass


class InvalidCredentialsError(Exception):
    pass


class AuthService:

    def __init__(self, repository: UserRepository):
        self._repository = repository

    # Creates the account and logs the user in (gives back a token)
    def register(self, username: str, password: str) -> User:
        if self._repository.find_by_username(username) is not None:
            raise UsernameTakenError("username already exists")

        salt = secrets.token_hex(16)
        user = User(
            username=username,
            password_hash=self._hash_password(password, salt),
            salt=salt,
            token=secrets.token_hex(32),
        )
        return self._repository.save(user)

    # Checks the password and gives a new token
    def login(self, username: str, password: str) -> User:
        user = self._repository.find_by_username(username)
        if user is None:
            raise InvalidCredentialsError("wrong username or password")

        if self._hash_password(password, user.salt) != user.password_hash:
            raise InvalidCredentialsError("wrong username or password")

        user.token = secrets.token_hex(32)
        self._repository.update_token(user.id, user.token)
        return user

    # Returns the user that owns the token, or None if nobody has it
    def get_user(self, token: str) -> User | None:
        return self._repository.find_by_token(token)

    def _hash_password(self, password: str, salt: str) -> str:
        # pbkdf2 = hashes many times so passwords are hard to guess
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
        return digest.hex()
