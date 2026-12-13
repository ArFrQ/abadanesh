from typing import Annotated

from fastapi import Depends

from src.core.database import AsyncSessionDep
from src.users.repository import UserRepository
from src.users.service import UserService


def get_user_service(db: AsyncSessionDep) -> UserService:
    return UserService(repository=UserRepository(db))


UserServiceDep = Annotated[UserService, Depends(get_user_service)]
