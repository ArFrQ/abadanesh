from typing import Any

from src.core.exceptions import InsufficientPrivilegesError
from src.core.security import get_password_hash
from src.users.exceptions import UserAlreadyExistsError, UserNotFoundError
from src.users.models import User, UserRole
from src.users.repository import UserRepository
from src.users.schemas import UserCreate, UserUpdate, UserUpdateMe


class UserService:
    """Business logic layer for user management."""

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    async def get_user(self, user_id: int) -> User:
        user = await self._repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError()
        return user

    async def list_users(self, skip: int = 0, limit: int = 100) -> list[User]:
        return await self._repository.list_users(skip=skip, limit=limit)

    async def create_user(self, user_in: UserCreate) -> User:
        await self._ensure_email_available(user_in.email)
        self._ensure_not_superadmin(user_in.role)
        return await self._create_user_record(user_in)

    async def update_me(self, current_user: User, user_update: UserUpdateMe) -> User:
        await self._ensure_email_available(
            user_update.email, current_email=current_user.email
        )
        return await self._apply_update(current_user.id, user_update)

    async def update_user(
        self,
        current_user: User,
        user_id: int,
        user_update: UserUpdate,
    ) -> User:
        user = await self.get_user(user_id)
        if user.id != current_user.id:
            self._ensure_not_superadmin(
                user.role,
                detail="You are not allowed to update this user due to role privileges.",
            )
        if user_update.role is not None:
            self._ensure_not_superadmin(
                user_update.role,
                detail="You are not allowed to assign this role due to role privileges.",
            )
        await self._ensure_email_available(user_update.email, current_email=user.email)
        return await self._apply_update(user_id, user_update)

    async def delete_user(self, current_user: User, user_id: int) -> None:
        user = await self.get_user(user_id)
        if user.id == current_user.id:
            raise InsufficientPrivilegesError("You are not allowed to delete yourself.")
        self._ensure_not_superadmin(
            user.role,
            detail="You are not allowed to delete this user due to role privileges.",
        )
        await self._repository.delete(user_id)

    async def ensure_superadmin(self, email: str, password: str) -> None:
        if await self._repository.get_by_email(email) is None:
            await self._create_user_record(
                UserCreate(
                    email=email,
                    password=password,
                    role=UserRole.super_admin,
                )
            )

    async def _create_user_record(self, user_in: UserCreate) -> User:
        new_user = User(
            first_name=user_in.first_name,
            last_name=user_in.last_name,
            email=user_in.email,
            hashed_password=get_password_hash(user_in.password),
            is_active=user_in.is_active,
            role=user_in.role,
        )
        return await self._repository.create(new_user)

    async def _apply_update(
        self, user_id: int, user_update: UserUpdate | UserUpdateMe
    ) -> User:
        fields: dict[str, Any] = user_update.model_dump(
            exclude_unset=True, exclude_none=True
        )
        if "password" in fields:
            fields["hashed_password"] = get_password_hash(fields.pop("password"))
        if not fields:
            return await self.get_user(user_id)

        updated = await self._repository.update(user_id, fields)
        if updated is None:
            raise UserNotFoundError()
        return updated

    async def _ensure_email_available(
        self,
        new_email: str | None,
        current_email: str | None = None,
    ) -> None:
        if (
            new_email
            and new_email != current_email
            and await self._repository.get_by_email(new_email) is not None
        ):
            raise UserAlreadyExistsError()

    @staticmethod
    def _ensure_not_superadmin(
        role: UserRole,
        detail: str = "The user doesn't have enough privileges",
    ) -> None:
        if role == UserRole.super_admin:
            raise InsufficientPrivilegesError(detail=detail)
