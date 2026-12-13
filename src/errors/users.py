from fastapi import HTTPException


class UserAlreadyExistsError(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=400,
            detail="The user with this email already exists in the system",
        )


class UserNotFoundError(HTTPException):
    def __init__(self) -> None:
        super().__init__(
            status_code=404,
            detail="User not found",
        )


class UserPrivilegesError(HTTPException):
    def __init__(self, detail: str = "The user doesn't have enough privileges") -> None:
        super().__init__(
            status_code=403,
            detail=detail,
        )


class UsernameOrPasswordInvalidError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=400, detail="Incorrect email or password")


class UserInactiveError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=400, detail="Inactive user")


class CredentialsValidationError(HTTPException):
    def __init__(self) -> None:
        super().__init__(status_code=401, detail="Could not validate credentials")
