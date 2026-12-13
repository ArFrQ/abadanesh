from collections.abc import AsyncGenerator
from typing import Annotated
from urllib.parse import quote_plus

from fastapi import Depends
from sqlalchemy.ext.asyncio import (
    AsyncAttrs,
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase, MappedAsDataclass

from src.core.config import settings


class Base(AsyncAttrs, DeclarativeBase, MappedAsDataclass):
    pass


def build_database_url() -> str:
    if settings.database_type == "sqlite":
        return f"sqlite+aiosqlite:///{settings.database_location}"
    password = quote_plus(settings.database_password or "")
    return (
        f"postgresql+asyncpg://{settings.database_user}:{password}"
        f"@{settings.database_server}/{settings.database_db}"
    )


def build_engine(database_url: str) -> AsyncEngine:
    if settings.database_type == "sqlite":
        return create_async_engine(url=database_url)
    return create_async_engine(
        url=database_url,
        pool_size=10,
        max_overflow=20,
        pool_timeout=30,
    )


SQLALCHEMY_DATABASE_URL = build_database_url()
engine = build_engine(SQLALCHEMY_DATABASE_URL)

Session = async_sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


async def get_db() -> AsyncGenerator[AsyncSession]:
    async with Session() as db:
        yield db


AsyncSessionDep = Annotated[AsyncSession, Depends(get_db)]
