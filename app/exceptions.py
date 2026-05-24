class AppError(Exception):
    """Base application exception."""

    status_code: int = 400
    detail: str = "Application error"

    def __init__(self, detail: str | None = None) -> None:
        super().__init__(detail or self.detail)
        if detail:
            self.detail = detail


class NotFoundError(AppError):
    status_code = 404
    detail = "Resource not found"


class AlreadyExistsError(AppError):
    status_code = 409
    detail = "Resource already exists"


class AuthenticationError(AppError):
    status_code = 401
    detail = "Authentication failed"


class PermissionDeniedError(AppError):
    status_code = 403
    detail = "Permission denied"
