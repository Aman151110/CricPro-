from __future__ import annotations

from datetime import date, datetime
from typing import Any


def _serialize_datetime(
    value: date | datetime | None,
) -> str | None:
    if value is None:
        return None

    return value.isoformat()


def serialize_authenticated_user(
    user: Any,
) -> dict[str, Any]:
    """
    Return safe user information.

    Password hashes and other private authentication details are never
    included.
    """

    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "first_name": user.first_name,
        "last_name": user.last_name,
        "full_name": user.full_name,
        "role": user.role,
        "is_active": user.is_active,
        "is_verified": user.is_verified,
        "last_login_at": _serialize_datetime(
            user.last_login_at
        ),
        "created_at": _serialize_datetime(
            getattr(
                user,
                "created_at",
                None,
            )
        ),
        "updated_at": _serialize_datetime(
            getattr(
                user,
                "updated_at",
                None,
            )
        ),
    }