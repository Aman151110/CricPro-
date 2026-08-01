from __future__ import annotations

import secrets
from functools import wraps
from hmac import compare_digest
from typing import Any, Callable

from flask import (
    current_app,
    request,
    session,
)

from app.common import ForbiddenError


def _csrf_session_key() -> str:
    return current_app.config.get(
        "AUTH_CSRF_SESSION_KEY",
        "_auth_csrf_token",
    )


def _csrf_header_name() -> str:
    return current_app.config.get(
        "AUTH_CSRF_HEADER_NAME",
        "X-CSRF-Token",
    )


def get_csrf_token() -> str:
    """
    Return the current session CSRF token.

    A new token is generated when the session does not yet have one.
    """

    session_key = _csrf_session_key()
    token = session.get(session_key)

    if not token:
        token = secrets.token_urlsafe(32)
        session[session_key] = token

    return token


def rotate_csrf_token() -> str:
    """
    Replace the session CSRF token.

    This should happen after login, logout, registration, and password
    changes.
    """

    token = secrets.token_urlsafe(32)
    session[_csrf_session_key()] = token

    return token


def validate_csrf_token() -> None:
    """
    Validate the CSRF token sent in the configured request header.
    """

    expected_token = session.get(
        _csrf_session_key()
    )

    provided_token = request.headers.get(
        _csrf_header_name(),
        "",
    )

    if (
        not expected_token
        or not provided_token
        or not compare_digest(
            str(expected_token),
            str(provided_token),
        )
    ):
        raise ForbiddenError(
            message=(
                "The security token is missing, "
                "expired, or invalid."
            ),
            errors={
                "csrf_token": [
                    (
                        "Load a fresh CSRF token and "
                        "submit it in the "
                        f"{_csrf_header_name()} header."
                    )
                ]
            },
            code="CSRF_FAILED",
        )


def csrf_protected(
    view_function: Callable[..., Any],
) -> Callable[..., Any]:
    """
    Require a valid CSRF token for a route.
    """

    @wraps(view_function)
    def wrapped_view(
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        validate_csrf_token()

        return view_function(
            *args,
            **kwargs,
        )

    return wrapped_view