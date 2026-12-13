from datetime import timedelta

from src.auth.exceptions import InactiveUserError, InvalidCredentialsError
from src.auth.schemas import Token
from src.core.config import settings
from src.core.security import create_access_token, verify_password
from src.users.models import User
from src.users.repository import UserRepository


class AuthService:
    """Business logic layer for authentication and token issuance."""

    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repository = user_repository

    async def authenticate(self, email: str, password: str) -> User:
        user = await self._user_repository.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError()
        if not user.is_active:
            raise InactiveUserError()
        return user

    async def login(self, email: str, password: str) -> Token:
        user = await self.authenticate(email=email, password=password)
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        return Token(
            access_token=create_access_token(user.id, expires_delta=expires_delta)
        )
