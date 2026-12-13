from src.core.exceptions import AppError


class UserAlreadyExistsError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=400,
            detail="The user with this email already exists in the system",
        )


class UserNotFoundError(AppError):
    def __init__(self) -> None:
        super().__init__(status_code=404, detail="User not found")
