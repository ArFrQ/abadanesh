from fastapi import APIRouter, Depends, Query, status

from src.auth.dependencies import CurrentUser, get_current_active_superadmin
from src.core.schemas import Message
from src.users.dependencies import UserServiceDep
from src.users.models import User
from src.users.schemas import UserCreate, UserPublic, UserUpdate, UserUpdateMe

router = APIRouter(tags=["users"], prefix="/users")


@router.get("/me", response_model=UserPublic)
async def get_user_me(current_user: CurrentUser) -> User:
    """Get the currently authenticated user's profile."""
    return current_user


@router.put("/me", response_model=UserPublic)
async def update_user_me(
    user_service: UserServiceDep,
    current_user: CurrentUser,
    user_update: UserUpdateMe,
) -> User:
    """Update the current user's own email, name, or password."""
    return await user_service.update_me(
        current_user=current_user, user_update=user_update
    )


@router.post(
    "",
    dependencies=[Depends(get_current_active_superadmin)],
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
)
async def create_user(
    user_service: UserServiceDep,
    user_in: UserCreate,
) -> User:
    """Create a new user (superadmin only)."""
    return await user_service.create_user(user_in)


@router.get(
    "",
    dependencies=[Depends(get_current_active_superadmin)],
    response_model=list[UserPublic],
)
async def get_users(
    user_service: UserServiceDep,
    limit: int = Query(100, ge=1, le=500),
    skip: int = Query(0, ge=0),
) -> list[User]:
    """List users (superadmin only)."""
    return await user_service.list_users(skip=skip, limit=limit)


@router.get(
    "/{user_id}",
    dependencies=[Depends(get_current_active_superadmin)],
    response_model=UserPublic,
)
async def read_user_by_id(
    user_id: int,
    user_service: UserServiceDep,
) -> User:
    """Get a specific user by ID (superadmin only)."""
    return await user_service.get_user(user_id)


@router.put(
    "/{user_id}",
    dependencies=[Depends(get_current_active_superadmin)],
    response_model=UserPublic,
)
async def update_user(
    user_service: UserServiceDep,
    current_user: CurrentUser,
    user_id: int,
    user_update: UserUpdate,
) -> User:
    """Update a user by ID (superadmin only)."""
    return await user_service.update_user(
        current_user=current_user,
        user_id=user_id,
        user_update=user_update,
    )


@router.delete("/{user_id}", dependencies=[Depends(get_current_active_superadmin)])
async def delete_user(
    user_service: UserServiceDep,
    current_user: CurrentUser,
    user_id: int,
) -> Message:
    """Delete a user by ID (superadmin only)."""
    await user_service.delete_user(current_user=current_user, user_id=user_id)
    return Message(message="User deleted successfully")
