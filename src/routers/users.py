from fastapi import APIRouter, Depends, HTTPException, Query

from src.crud import users as users_crud
from src.dependencies import (
    AsyncSessionDep,
    CurrentUser,
    get_current_active_superadmin,
)
from src.errors.users import UserAlreadyExistsError, UserPrivilegesError
from src.models.users import UserRole, Users
from src.schemas.core import Message
from src.schemas.users import UserCreate, UserPublic, UserUpdate, UserUpdateMe

router = APIRouter(tags=["users"], prefix="/users")


def _ensure_not_superadmin_role(
    role: UserRole,
    detail: str = "The user doesn't have enough privileges",
) -> None:
    if role == UserRole.super_admin:
        raise UserPrivilegesError(detail=detail)


async def _ensure_email_available(
    db: AsyncSessionDep,
    new_email: str | None,
    current_email: str | None = None,
) -> None:
    if (
        new_email
        and new_email != current_email
        and await users_crud.get_user_by_email(db=db, email=new_email)
    ):
        raise UserAlreadyExistsError()


@router.get("/me", response_model=UserPublic)
async def get_user_me(current_user: CurrentUser) -> Users:
    """Get the currently authenticated user's profile."""
    return current_user


@router.put("/me", response_model=UserPublic)
async def update_user_me(
    db: AsyncSessionDep,
    current_user: CurrentUser,
    user_update: UserUpdateMe,
) -> Users:
    """Update the current user's own email, name, or password."""
    await _ensure_email_available(
        db=db, new_email=user_update.email, current_email=current_user.email
    )
    return await users_crud.update_user(
        db=db, user_id=current_user.id, user_update=user_update
    )


@router.post(
    "",
    dependencies=[Depends(get_current_active_superadmin)],
    response_model=UserPublic,
)
async def create_user(
    db: AsyncSessionDep,
    user_in: UserCreate,
) -> Users:
    """Create a new user (superadmin only)."""
    await _ensure_email_available(db=db, new_email=user_in.email)
    _ensure_not_superadmin_role(user_in.role)
    return await users_crud.create_user(db=db, user_create=user_in)


@router.get(
    "",
    dependencies=[Depends(get_current_active_superadmin)],
    response_model=list[UserPublic],
)
async def get_users(
    db: AsyncSessionDep,
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
) -> list[Users]:
    """List users (superadmin only)."""
    return await users_crud.get_users(db=db, skip=skip, limit=limit)


@router.get(
    "/{user_id}",
    dependencies=[Depends(get_current_active_superadmin)],
    response_model=UserPublic,
)
async def read_user_by_id(user_id: int, db: AsyncSessionDep) -> Users:
    """Get a specific user by ID (superadmin only)."""
    return await users_crud.get_user(db=db, user_id=user_id)


@router.put(
    "/{user_id}",
    dependencies=[Depends(get_current_active_superadmin)],
    response_model=UserPublic,
)
async def update_user(
    db: AsyncSessionDep,
    current_user: CurrentUser,
    user_id: int,
    user_update: UserUpdate,
) -> Users:
    """Update a user by ID (superadmin only)."""
    user = await users_crud.get_user(db=db, user_id=user_id)
    if user.id != current_user.id:
        _ensure_not_superadmin_role(
            user.role,
            detail="You are not allowed to update this user due to role privileges.",
        )
    if user_update.role is not None:
        _ensure_not_superadmin_role(
            user_update.role,
            detail="You are not allowed to assign this role due to role privileges.",
        )
    await _ensure_email_available(
        db=db, new_email=user_update.email, current_email=user.email
    )
    return await users_crud.update_user(db=db, user_id=user_id, user_update=user_update)


@router.delete("/{user_id}", dependencies=[Depends(get_current_active_superadmin)])
async def delete_user(
    db: AsyncSessionDep,
    current_user: CurrentUser,
    user_id: int,
) -> Message:
    """Delete a user by ID (superadmin only)."""
    user = await users_crud.get_user(db=db, user_id=user_id)
    if user.id == current_user.id:
        raise HTTPException(
            status_code=403, detail="You are not allowed to delete yourself."
        )
    _ensure_not_superadmin_role(
        user.role,
        detail="You are not allowed to delete this user due to role privileges.",
    )
    await users_crud.delete_user(db=db, user_id=user_id)
    return Message(message="User deleted successfully")
