from functools import lru_cache

from fastapi import APIRouter, Depends, Header, HTTPException, status
from pydantic import BaseModel, Field

from core.models.entities.user import User
from core.services.auth_service import AuthService, InvalidCredentialsError, UsernameTakenError
from infrastructure.user_repository import PostgresUserRepository


class AuthRequest(BaseModel):
    username: str = Field(min_length=3, max_length=30)
    password: str = Field(min_length=4, max_length=100)


class UserResponse(BaseModel):
    id: int
    username: str
    token: str

    @classmethod
    def from_entity(cls, user: User) -> "UserResponse":
        return cls(id=user.id, username=user.username, token=user.token)


@lru_cache
def get_auth_service() -> AuthService:
    return AuthService(PostgresUserRepository())


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(body: AuthRequest, service: AuthService = Depends(get_auth_service)) -> UserResponse:
    try:
        user = service.register(body.username, body.password)
    except UsernameTakenError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, str(error))
    return UserResponse.from_entity(user)


@router.post("/login", response_model=UserResponse)
def login(body: AuthRequest, service: AuthService = Depends(get_auth_service)) -> UserResponse:
    try:
        user = service.login(body.username, body.password)
    except InvalidCredentialsError as error:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(error))
    return UserResponse.from_entity(user)


# The frontend sends "Authorization: Bearer <token>" to know who is logged in
@router.get("/me", response_model=UserResponse)
def me(authorization: str = Header(""), service: AuthService = Depends(get_auth_service)) -> UserResponse:
    token = authorization.replace("Bearer ", "")
    user = service.get_user(token) if token else None
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "not logged in")
    return UserResponse.from_entity(user)
