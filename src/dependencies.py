from collections.abc import AsyncGenerator
from typing import Annotated

import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from src import security
from src.config import settings
from src.database import Session
from src.errors.users import (
    CredentialsValidationError,
    UserInactiveError,
    UserNotFoundError,
    UserPrivilegesError,
)
from src.models.users import UserRole, Users
from src.schemas.core import TokenPayload


async def get_db() -> AsyncGenerator[AsyncSession]:
    async with Session() as db:
        yield db


AsyncSessionDep = Annotated[AsyncSession, Depends(get_db)]

oauth2_schema = OAuth2PasswordBearer(tokenUrl="/login/access-token")

TokenDep = Annotated[str, Depends(oauth2_schema)]


async def get_current_user(db: AsyncSessionDep, token: TokenDep) -> Users:
    try:
        payload = jwt.decode(  # pyright: ignore[reportUnknownMemberType]
            jwt=token, key=settings.SECRET_KEY, algorithms=[security.ALGORITHM]
        )
        token_data = TokenPayload(**payload)
        user_id = int(token_data.sub)
    except (InvalidTokenError, ValidationError, ValueError):
        raise CredentialsValidationError()

    user = await db.get(Users, user_id)
    if not user:
        raise UserNotFoundError()
    if not user.is_active:
        raise UserInactiveError()

    return user


CurrentUser = Annotated[Users, Depends(get_current_user)]


def get_current_active_superadmin(current_user: CurrentUser) -> Users:
    if current_user.role != UserRole.super_admin:
        raise UserPrivilegesError()
    return current_user
