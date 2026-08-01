from __future__ import annotations

import re
from typing import Any

from app.common import PayloadValidator


USERNAME_PATTERN = re.compile(
    r"^[a-zA-Z0-9_]+$"
)


def _validate_password_strength(
    validator: PayloadValidator,
    password: str | None,
    *,
    field_name: str,
) -> None:
    if password is None:
        return

    if not any(
        character.islower()
        for character in password
    ):
        validator.add_error(
            field_name,
            (
                f"{field_name} must contain at least "
                "one lowercase letter."
            ),
        )

    if not any(
        character.isupper()
        for character in password
    ):
        validator.add_error(
            field_name,
            (
                f"{field_name} must contain at least "
                "one uppercase letter."
            ),
        )

    if not any(
        character.isdigit()
        for character in password
    ):
        validator.add_error(
            field_name,
            (
                f"{field_name} must contain at least "
                "one number."
            ),
        )


def validate_register_payload(
    payload: dict[str, Any],
) -> dict[str, Any]:
    validator = PayloadValidator(payload)

    validator.reject_unknown_fields(
        {
            "username",
            "email",
            "password",
            "password_confirmation",
            "first_name",
            "last_name",
        }
    )

    username = validator.string(
        "username",
        required=True,
        min_length=3,
        max_length=50,
    )

    email = validator.email(
        "email",
        required=True,
        max_length=255,
    )

    first_name = validator.string(
        "first_name",
        required=True,
        min_length=2,
        max_length=100,
    )

    last_name = validator.string(
        "last_name",
        required=False,
        allow_blank=True,
        max_length=100,
    )

    password = validator.string(
        "password",
        required=True,
        min_length=8,
        max_length=128,
    )

    password_confirmation = validator.string(
        "password_confirmation",
        required=True,
        min_length=8,
        max_length=128,
    )

    if username and not USERNAME_PATTERN.fullmatch(
        username
    ):
        validator.add_error(
            "username",
            (
                "username may contain only letters, "
                "numbers, and underscores."
            ),
        )

    _validate_password_strength(
        validator,
        password,
        field_name="password",
    )

    if (
        password is not None
        and password_confirmation is not None
        and password != password_confirmation
    ):
        validator.add_error(
            "password_confirmation",
            "The password confirmation does not match.",
        )

    validator.raise_if_invalid()

    return {
        "username": username.lower(),
        "email": email.lower(),
        "password": password,
        "first_name": first_name,
        "last_name": last_name or None,
    }


def validate_login_payload(
    payload: dict[str, Any],
) -> dict[str, Any]:
    validator = PayloadValidator(payload)

    validator.reject_unknown_fields(
        {
            "identifier",
            "password",
            "remember",
        }
    )

    identifier = validator.string(
        "identifier",
        required=True,
        min_length=3,
        max_length=255,
    )

    password = validator.string(
        "password",
        required=True,
        min_length=1,
        max_length=128,
    )

    remember = validator.boolean(
        "remember",
        default=False,
    )

    validator.raise_if_invalid()

    return {
        "identifier": identifier.lower(),
        "password": password,
        "remember": bool(remember),
    }


def validate_change_password_payload(
    payload: dict[str, Any],
) -> dict[str, Any]:
    validator = PayloadValidator(payload)

    validator.reject_unknown_fields(
        {
            "current_password",
            "new_password",
            "new_password_confirmation",
        }
    )

    current_password = validator.string(
        "current_password",
        required=True,
        min_length=1,
        max_length=128,
    )

    new_password = validator.string(
        "new_password",
        required=True,
        min_length=8,
        max_length=128,
    )

    new_password_confirmation = validator.string(
        "new_password_confirmation",
        required=True,
        min_length=8,
        max_length=128,
    )

    _validate_password_strength(
        validator,
        new_password,
        field_name="new_password",
    )

    if (
        new_password is not None
        and new_password_confirmation is not None
        and new_password
        != new_password_confirmation
    ):
        validator.add_error(
            "new_password_confirmation",
            "The password confirmation does not match.",
        )

    if (
        current_password is not None
        and new_password is not None
        and current_password == new_password
    ):
        validator.add_error(
            "new_password",
            (
                "The new password must be different "
                "from the current password."
            ),
        )

    validator.raise_if_invalid()

    return {
        "current_password": current_password,
        "new_password": new_password,
    }