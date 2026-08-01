from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import func, or_, select

from app.common import (
    ConflictError,
    ForbiddenError,
    UnauthorizedError,
)
from app.extensions import db
from app.models.core import User


def _utc_now_naive() -> datetime:
    """
    Return UTC time without timezone information.

    The current User.last_login_at column uses a standard SQLAlchemy
    DateTime column.
    """

    return datetime.now(
        timezone.utc
    ).replace(
        tzinfo=None
    )


def get_user_by_identifier(
    identifier: str,
) -> User | None:
    """
    Find a user using either username or email.
    """

    normalized_identifier = (
        identifier.strip().lower()
    )

    statement = select(User).where(
        or_(
            func.lower(User.username)
            == normalized_identifier,
            func.lower(User.email)
            == normalized_identifier,
        )
    )

    return (
        db.session.execute(statement)
        .scalars()
        .one_or_none()
    )


def _username_exists(
    username: str,
) -> bool:
    statement = select(User.id).where(
        func.lower(User.username)
        == username.lower()
    )

    return (
        db.session.execute(statement)
        .scalar_one_or_none()
        is not None
    )


def _email_exists(
    email: str,
) -> bool:
    statement = select(User.id).where(
        func.lower(User.email)
        == email.lower()
    )

    return (
        db.session.execute(statement)
        .scalar_one_or_none()
        is not None
    )


def register_user(
    data: dict[str, Any],
) -> User:
    username = data["username"].strip().lower()
    email = data["email"].strip().lower()

    if _username_exists(username):
        raise ConflictError(
            message="That username is already registered.",
            errors={
                "username": [
                    "Choose a different username."
                ]
            },
            code="USERNAME_ALREADY_EXISTS",
        )

    if _email_exists(email):
        raise ConflictError(
            message="That email address is already registered.",
            errors={
                "email": [
                    "Use a different email address."
                ]
            },
            code="EMAIL_ALREADY_EXISTS",
        )

    user = User(
        username=username,
        email=email,
        first_name=data["first_name"],
        last_name=data.get("last_name"),
        role="USER",
        is_active=True,
        is_verified=False,
    )

    user.set_password(
        data["password"]
    )

    db.session.add(user)
    db.session.commit()
    db.session.refresh(user)

    return user


def authenticate_user(
    *,
    identifier: str,
    password: str,
) -> User:
    user = get_user_by_identifier(
        identifier
    )

    if (
        user is None
        or not user.check_password(password)
    ):
        raise UnauthorizedError(
            message=(
                "The username, email, or password "
                "is incorrect."
            ),
            errors={
                "credentials": [
                    "Invalid login credentials."
                ]
            },
            code="INVALID_CREDENTIALS",
        )

    if not user.is_active:
        raise ForbiddenError(
            message=(
                "This account is inactive and "
                "cannot be used to log in."
            ),
            errors={
                "account": [
                    "Contact an administrator."
                ]
            },
            code="ACCOUNT_INACTIVE",
        )

    user.last_login_at = _utc_now_naive()

    db.session.commit()

    return user


def change_user_password(
    *,
    user: User,
    current_password: str,
    new_password: str,
) -> User:
    if not user.check_password(
        current_password
    ):
        raise UnauthorizedError(
            message="The current password is incorrect.",
            errors={
                "current_password": [
                    "The current password is incorrect."
                ]
            },
            code="INVALID_CURRENT_PASSWORD",
        )

    if user.check_password(
        new_password
    ):
        raise ConflictError(
            message=(
                "The new password must be different "
                "from the current password."
            ),
            errors={
                "new_password": [
                    "Choose a different password."
                ]
            },
            code="PASSWORD_NOT_CHANGED",
        )

    user.set_password(
        new_password
    )

    db.session.commit()

    return user