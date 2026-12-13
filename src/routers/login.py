from datetime import timedelta
from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from src import security
from src.config import settings
from src.crud import users as users_crud
from src.dependencies import AsyncSessionDep
from src.errors.users import UserInactiveError, UsernameOrPasswordInvalidError
from src.schemas.core import Token

router = APIRouter(tags=["login"])


@router.post("/login/access-token")
async def login_access_token(
    db: AsyncSessionDep,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    """OAuth2-compatible token login; returns a JWT access token."""
    user = await users_crud.authenticate(
        db=db, email=form_data.username, password=form_data.password
    )
    if not user:
        raise UsernameOrPasswordInvalidError()
    if not user.is_active:
        raise UserInactiveError()
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return Token(
        access_token=security.create_access_token(
            user.id, expires_delta=access_token_expires
        )
    )
