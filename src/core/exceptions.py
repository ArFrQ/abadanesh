class AppError(Exception):
    """Base domain exception mapped to an HTTP error response."""

    def __init__(
        self,
        status_code: int,
        detail: str,
        headers: dict[str, str] | None = None,
    ) -> None:
        self.status_code = status_code
        self.detail = detail
        self.headers = headers
        super().__init__(detail)


class InsufficientPrivilegesError(AppError):
    def __init__(self, detail: str = "The user doesn't have enough privileges") -> None:
        super().__init__(status_code=403, detail=detail)
