from sqlalchemy.ext.asyncio import AsyncSession

from src.core.config import settings
from src.core.database import Base, engine
from src.users.repository import UserRepository
from src.users.service import UserService


async def create_tables() -> None:
    """Create database tables if they do not exist."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def init_db(db: AsyncSession) -> None:
    """Seed the initial superadmin user if not already present."""
    user_service = UserService(repository=UserRepository(db))
    await user_service.ensure_superadmin(
        email=settings.FIRST_SUPERADMIN,
        password=settings.FIRST_SUPERADMIN_PASSWORD,
    )
