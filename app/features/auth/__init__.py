from __future__ import annotations

from typing import Any

from app.common import error_response
from app.extensions import db, login_manager
from app.models.core import User

from .decorators import (
    roles_required,
    verified_user_required,
)
from .routes import auth_bp
from .security import (
    csrf_protected,
    get_csrf_token,
    rotate_csrf_token,
)


@login_manager.user_loader
def load_user(
    user_id: str,
) -> User | None:
    """
    Load a user from the Flask-Login session.
    """

    try:
        normalized_user_id = int(user_id)
    except (TypeError, ValueError):
        return None

    user = db.session.get(
        User,
        normalized_user_id,
    )

    if user is None or not user.is_active:
        return None

    return user


@login_manager.unauthorized_handler
def handle_unauthorized() -> tuple[Any, int]:
    return error_response(
        message="Authentication is required.",
        errors={
            "authentication": [
                "Log in to access this resource."
            ]
        },
        code="UNAUTHORIZED",
        status_code=401,
    )


__all__ = [
    "auth_bp",
    "csrf_protected",
    "get_csrf_token",
    "rotate_csrf_token",
    "roles_required",
    "verified_user_required",
]