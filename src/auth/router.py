from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from src.auth.dependencies import AuthServiceDep
from src.auth.schemas import Token

router = APIRouter(tags=["auth"])


@router.post("/login/access-token")
async def login_access_token(
    auth_service: AuthServiceDep,
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    """OAuth2-compatible token login; returns a JWT access token."""
    return await auth_service.login(
        email=form_data.username,
        password=form_data.password,
    )
