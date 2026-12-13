from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from passlib.context import CryptContext  # pyright: ignore[reportMissingTypeStubs]

from src.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

ALGORITHM = "HS256"


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
        plain_password, hashed_password
    )


def get_password_hash(password: str) -> str:
    return pwd_context.hash(  # pyright: ignore[reportUnknownMemberType, reportUnknownVariableType]
        password
    )


def create_access_token(subject: int | str, expires_delta: timedelta) -> str:
    expire = datetime.now(UTC) + expires_delta
    to_encode: dict[str, str | datetime] = {"sub": str(subject), "exp": expire}
    return jwt.encode(  # pyright: ignore[reportUnknownMemberType]
        payload=to_encode,
        key=settings.SECRET_KEY,
        algorithm=ALGORITHM,
    )


def decode_access_token(token: str) -> dict[str, Any]:
    return jwt.decode(  # pyright: ignore[reportUnknownMemberType]
        jwt=token,
        key=settings.SECRET_KEY,
        algorithms=[ALGORITHM],
    )
