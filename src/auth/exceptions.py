from src.core.exceptions import AppError


class InvalidCredentialsError(AppError):
    def __init__(self) -> None:
        super().__init__(status_code=400, detail="Incorrect email or password")


class InactiveUserError(AppError):
    def __init__(self) -> None:
        super().__init__(status_code=400, detail="Inactive user")


class CredentialsValidationError(AppError):
    def __init__(self) -> None:
        super().__init__(
            status_code=401,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
