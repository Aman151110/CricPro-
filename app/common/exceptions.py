from __future__ import annotations

from typing import Any


class APIError(Exception):
    """
    Base exception for expected API errors.

    All custom API exceptions should inherit from this class so they
    produce the same JSON response structure.
    """

    status_code = 500
    default_message = "An unexpected API error occurred."
    default_code = "API_ERROR"

    def __init__(
        self,
        message: str | None = None,
        *,
        errors: Any = None,
        status_code: int | None = None,
        code: str | None = None,
    ) -> None:
        self.message = message or self.default_message
        self.errors = errors
        self.code = code or self.default_code

        if status_code is not None:
            self.status_code = status_code

        super().__init__(self.message)

    def to_dict(self) -> dict[str, Any]:
        return {
            "success": False,
            "message": self.message,
            "data": None,
            "errors": self.errors,
            "code": self.code,
        }


class BadRequestError(APIError):
    status_code = 400
    default_message = "The request is invalid."
    default_code = "BAD_REQUEST"


class ValidationError(APIError):
    status_code = 400
    default_message = "The submitted data is invalid."
    default_code = "VALIDATION_ERROR"


class UnauthorizedError(APIError):
    status_code = 401
    default_message = "Authentication is required."
    default_code = "UNAUTHORIZED"


class ForbiddenError(APIError):
    status_code = 403
    default_message = "You do not have permission to perform this action."
    default_code = "FORBIDDEN"


class NotFoundError(APIError):
    status_code = 404
    default_message = "The requested resource was not found."
    default_code = "NOT_FOUND"

    def __init__(
        self,
        resource: str | None = None,
        identifier: Any = None,
        message: str | None = None,
        *,
        errors: Any = None,
    ) -> None:
        if message is None and resource:
            message = f"{resource} was not found."

            if identifier is not None:
                message = f"{resource} with identifier '{identifier}' was not found."

        super().__init__(
            message,
            errors=errors,
        )


class ConflictError(APIError):
    status_code = 409
    default_message = "The request conflicts with an existing resource."
    default_code = "CONFLICT"


class MethodNotAllowedError(APIError):
    status_code = 405
    default_message = "This HTTP method is not allowed."
    default_code = "METHOD_NOT_ALLOWED"


class UnprocessableEntityError(APIError):
    status_code = 422
    default_message = "The request could not be processed."
    default_code = "UNPROCESSABLE_ENTITY"


class TooManyRequestsError(APIError):
    status_code = 429
    default_message = "Too many requests were received."
    default_code = "TOO_MANY_REQUESTS"


class InternalServerError(APIError):
    status_code = 500
    default_message = "An unexpected server error occurred."
    default_code = "INTERNAL_SERVER_ERROR"