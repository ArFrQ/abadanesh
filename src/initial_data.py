from sqlalchemy.ext.asyncio import AsyncSession

from src.config import settings
from src.crud import users as users_crud
from src.database import engine
from src.models import Base
from src.models.users import UserRole
from src.schemas.users import UserCreate


async def create_tables() -> None:
    """Create database tables if they do not exist."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def init_db(db: AsyncSession) -> None:
    """Seed the initial superadmin user if not already present."""
    user = await users_crud.get_user_by_email(db=db, email=settings.FIRST_SUPERADMIN)
    if not user:
        user_in = UserCreate(
            email=settings.FIRST_SUPERADMIN,
            password=settings.FIRST_SUPERADMIN_PASSWORD,
            role=UserRole.super_admin,
        )
        await users_crud.create_user(db=db, user_create=user_in)
