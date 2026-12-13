from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError

from src.auth.exceptions import CredentialsValidationError, InactiveUserError
from src.auth.schemas import TokenPayload
from src.auth.service import AuthService
from src.core.database import AsyncSessionDep
from src.core.exceptions import InsufficientPrivilegesError
from src.core.security import decode_access_token
from src.users.exceptions import UserNotFoundError
from src.users.models import User, UserRole
from src.users.repository import UserRepository

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/login/access-token")

TokenDep = Annotated[str, Depends(oauth2_schema)]


def get_auth_service(db: AsyncSessionDep) -> AuthService:
    return AuthService(user_repository=UserRepository(db))


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


async def get_current_user(db: AsyncSessionDep, token: TokenDep) -> User:
    try:
        payload = decode_access_token(token)
        token_data = TokenPayload(**payload)
        user_id = int(token_data.sub)
    except (InvalidTokenError, ValidationError, ValueError):
        raise CredentialsValidationError()

    user = await UserRepository(db).get_by_id(user_id)
    if user is None:
        raise UserNotFoundError()
    if not user.is_active:
        raise InactiveUserError()
    return user


CurrentUser = Annotated[User, Depends(get_current_user)]


def get_current_active_superadmin(current_user: CurrentUser) -> User:
    if current_user.role != UserRole.super_admin:
        raise InsufficientPrivilegesError()
    return current_user
