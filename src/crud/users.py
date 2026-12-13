from sqlalchemy import delete, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.errors.users import UserNotFoundError
from src.models.users import Users
from src.schemas.users import UserCreate, UserUpdate, UserUpdateMe
from src.security import get_password_hash, verify_password


async def create_user(db: AsyncSession, user_create: UserCreate) -> Users:
    """Create a new user in the database."""
    new_user = Users(
        first_name=user_create.first_name,
        last_name=user_create.last_name,
        email=user_create.email,
        hashed_password=get_password_hash(user_create.password),
        is_active=user_create.is_active,
        role=user_create.role,
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


async def update_user(
    db: AsyncSession, user_id: int, user_update: UserUpdate | UserUpdateMe
) -> Users:
    """Update an existing user with the provided non-null fields."""
    updated_fields = user_update.model_dump(exclude_unset=True, exclude_none=True)
    if "password" in updated_fields:
        updated_fields["hashed_password"] = get_password_hash(
            updated_fields.pop("password")
        )
    if not updated_fields:
        return await get_user(db=db, user_id=user_id)

    stmt = (
        update(Users).where(Users.id == user_id).values(updated_fields).returning(Users)
    )
    result = (await db.scalars(stmt)).first()
    if result is None:
        raise UserNotFoundError()
    await db.commit()
    await db.refresh(result)
    return result


async def get_user_by_email(db: AsyncSession, email: str) -> Users | None:
    """Fetch a user by email address, or None if not found."""
    stmt = select(Users).where(Users.email == email)
    return await db.scalar(stmt)


async def get_users(
    db: AsyncSession,
    skip: int = 0,
    limit: int = 100,
) -> list[Users]:
    """Fetch a list of users."""
    stmt = select(Users).order_by(Users.id).offset(skip).limit(limit)
    return list(await db.scalars(stmt))


async def get_user(db: AsyncSession, user_id: int) -> Users:
    """Fetch a user by ID or raise UserNotFoundError."""
    stmt = select(Users).where(Users.id == user_id)
    result = await db.scalar(stmt)
    if result is None:
        raise UserNotFoundError()
    return result


async def authenticate(db: AsyncSession, email: str, password: str) -> Users | None:
    """Verify email and password, returning the matching user or None."""
    user = await get_user_by_email(db=db, email=email)
    if user and verify_password(password, user.hashed_password):
        return user
    return None


async def delete_user(db: AsyncSession, user_id: int) -> None:
    """Delete a user by ID."""
    stmt = delete(Users).where(Users.id == user_id)
    await db.execute(stmt)
    await db.commit()
