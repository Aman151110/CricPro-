from __future__ import annotations

from functools import wraps
from typing import Any, Callable

from flask_login import (
    current_user,
    login_required,
)

from app.common import ForbiddenError


def roles_required(
    *allowed_roles: str,
) -> Callable[..., Any]:
    """
    Require an authenticated user with one of the allowed roles.

    Example:

        @roles_required("ADMIN", "SCORER")
        def scoring_route():
            ...
    """

    normalized_roles = {
        role.strip().upper()
        for role in allowed_roles
        if role and role.strip()
    }

    if not normalized_roles:
        raise ValueError(
            "At least one role is required."
        )

    def decorator(
        view_function: Callable[..., Any],
    ) -> Callable[..., Any]:
        @login_required
        @wraps(view_function)
        def wrapped_view(
            *args: Any,
            **kwargs: Any,
        ) -> Any:
            if current_user.role not in normalized_roles:
                raise ForbiddenError(
                    message=(
                        "You do not have the required "
                        "role for this action."
                    ),
                    errors={
                        "required_roles": sorted(
                            normalized_roles
                        ),
                        "current_role": (
                            current_user.role
                        ),
                    },
                    code="INSUFFICIENT_ROLE",
                )

            return view_function(
                *args,
                **kwargs,
            )

        return wrapped_view

    return decorator


def verified_user_required(
    view_function: Callable[..., Any],
) -> Callable[..., Any]:
    """
    Require an authenticated and verified user.
    """

    @login_required
    @wraps(view_function)
    def wrapped_view(
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        if not current_user.is_verified:
            raise ForbiddenError(
                message=(
                    "A verified account is required "
                    "for this action."
                ),
                errors={
                    "account": [
                        "Verify your account first."
                    ]
                },
                code="ACCOUNT_NOT_VERIFIED",
            )

        return view_function(
            *args,
            **kwargs,
        )

    return wrapped_view