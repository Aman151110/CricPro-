from __future__ import annotations

from typing import Any

from flask import Flask, current_app
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from werkzeug.exceptions import HTTPException

from app.common.exceptions import APIError
from app.common.responses import error_response
from app.extensions import db


def _rollback_database_session() -> None:
    try:
        db.session.rollback()
    except Exception:
        current_app.logger.exception(
            "Database session rollback failed."
        )


def _http_error_code(status_code: int) -> str:
    return {
        400: "BAD_REQUEST",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        409: "CONFLICT",
        413: "PAYLOAD_TOO_LARGE",
        415: "UNSUPPORTED_MEDIA_TYPE",
        422: "UNPROCESSABLE_ENTITY",
        429: "TOO_MANY_REQUESTS",
        500: "INTERNAL_SERVER_ERROR",
        502: "BAD_GATEWAY",
        503: "SERVICE_UNAVAILABLE",
    }.get(
        status_code,
        "HTTP_ERROR",
    )


def register_error_handlers(app: Flask) -> None:
    """
    Register global JSON error handlers for the Flask application.
    """

    @app.errorhandler(APIError)
    def handle_api_error(
        error: APIError,
    ) -> tuple[Any, int]:
        return error_response(
            message=error.message,
            errors=error.errors,
            code=error.code,
            status_code=error.status_code,
        )

    @app.errorhandler(IntegrityError)
    def handle_integrity_error(
        error: IntegrityError,
    ) -> tuple[Any, int]:
        _rollback_database_session()

        current_app.logger.warning(
            "Database integrity error: %s",
            error,
        )

        return error_response(
            message=(
                "The requested operation conflicts with "
                "existing database data."
            ),
            errors={
                "database": [
                    (
                        "A unique, relational, or validation "
                        "constraint was violated."
                    )
                ]
            },
            code="DATABASE_CONFLICT",
            status_code=409,
        )

    @app.errorhandler(SQLAlchemyError)
    def handle_sqlalchemy_error(
        error: SQLAlchemyError,
    ) -> tuple[Any, int]:
        _rollback_database_session()

        current_app.logger.exception(
            "Unhandled SQLAlchemy error.",
        )

        return error_response(
            message="A database operation failed.",
            errors=None,
            code="DATABASE_ERROR",
            status_code=500,
        )

    @app.errorhandler(HTTPException)
    def handle_http_exception(
        error: HTTPException,
    ) -> tuple[Any, int]:
        status_code = error.code or 500

        return error_response(
            message=error.description or error.name,
            errors=None,
            code=_http_error_code(status_code),
            status_code=status_code,
        )

    @app.errorhandler(Exception)
    def handle_unexpected_exception(
        error: Exception,
    ) -> tuple[Any, int]:
        _rollback_database_session()

        current_app.logger.exception(
            "Unhandled application exception.",
        )

        error_details = None

        if current_app.debug:
            error_details = {
                "exception": error.__class__.__name__,
                "detail": str(error),
            }

        return error_response(
            message="An unexpected server error occurred.",
            errors=error_details,
            code="INTERNAL_SERVER_ERROR",
            status_code=500,
        )