from typing import Any

from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.users.models import User


class UserRepository:
    """Data access layer for User entities."""

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_by_id(self, user_id: int) -> User | None:
        return await self._db.get(User, user_id)

    async def get_by_email(self, email: str) -> User | None:
        stmt = select(User).where(User.email == email)
        return await self._db.scalar(stmt)

    async def list_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        stmt = select(User).order_by(User.id).offset(skip).limit(limit)
        return list(await self._db.scalars(stmt))

    async def create(self, user: User) -> User:
        self._db.add(user)
        await self._db.commit()
        await self._db.refresh(user)
        return user

    async def update(self, user_id: int, fields: dict[str, Any]) -> User | None:
        stmt = update(User).where(User.id == user_id).values(fields).returning(User)
        result = (await self._db.scalars(stmt)).first()
        if result is None:
            return None
        await self._db.commit()
        await self._db.refresh(result)
        return result

    async def delete(self, user_id: int) -> None:
        stmt = delete(User).where(User.id == user_id)
        await self._db.execute(stmt)
        await self._db.commit()
