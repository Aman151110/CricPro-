from __future__ import annotations

import re
from datetime import date, datetime
from typing import Any, Iterable, Mapping

from app.common.exceptions import ValidationError


EMAIL_PATTERN = re.compile(
    r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
    r"@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
)


def require_json_object(payload: Any) -> dict[str, Any]:
    """
    Ensure a request body is a JSON object.
    """

    if payload is None:
        raise ValidationError(
            message="A JSON request body is required.",
            errors={
                "body": [
                    "Request body cannot be empty."
                ]
            },
        )

    if not isinstance(payload, dict):
        raise ValidationError(
            message="The JSON request body must be an object.",
            errors={
                "body": [
                    "Expected a JSON object."
                ]
            },
        )

    return payload


class PayloadValidator:
    """
    Collect validation errors for an incoming request payload.

    Example:

        validator = PayloadValidator(request.get_json())

        full_name = validator.string(
            "full_name",
            required=True,
            min_length=2,
            max_length=150,
        )

        age = validator.integer(
            "age",
            required=True,
            minimum=3,
            maximum=100,
        )

        validator.raise_if_invalid()
    """

    def __init__(
        self,
        payload: Mapping[str, Any] | None,
    ) -> None:
        self.payload = dict(payload or {})
        self.errors: dict[str, list[str]] = {}

    def add_error(
        self,
        field_name: str,
        message: str,
    ) -> None:
        self.errors.setdefault(
            field_name,
            [],
        ).append(message)

    def has_field(
        self,
        field_name: str,
    ) -> bool:
        return field_name in self.payload

    def raw(
        self,
        field_name: str,
        *,
        required: bool = False,
        default: Any = None,
    ) -> Any:
        if field_name not in self.payload:
            if required:
                self.add_error(
                    field_name,
                    f"{field_name} is required.",
                )

            return default

        value = self.payload[field_name]

        if required and value is None:
            self.add_error(
                field_name,
                f"{field_name} is required.",
            )

        return value

    def string(
        self,
        field_name: str,
        *,
        required: bool = False,
        allow_blank: bool = False,
        min_length: int | None = None,
        max_length: int | None = None,
        strip: bool = True,
        default: str | None = None,
    ) -> str | None:
        value = self.raw(
            field_name,
            required=required,
            default=default,
        )

        if value is None:
            return None

        if not isinstance(value, str):
            self.add_error(
                field_name,
                f"{field_name} must be a string.",
            )
            return None

        if strip:
            value = value.strip()

        if not value and not allow_blank:
            self.add_error(
                field_name,
                f"{field_name} cannot be blank.",
            )
            return None

        if min_length is not None and len(value) < min_length:
            self.add_error(
                field_name,
                (
                    f"{field_name} must contain at least "
                    f"{min_length} characters."
                ),
            )

        if max_length is not None and len(value) > max_length:
            self.add_error(
                field_name,
                (
                    f"{field_name} cannot contain more than "
                    f"{max_length} characters."
                ),
            )

        return value

    def integer(
        self,
        field_name: str,
        *,
        required: bool = False,
        minimum: int | None = None,
        maximum: int | None = None,
        default: int | None = None,
    ) -> int | None:
        value = self.raw(
            field_name,
            required=required,
            default=default,
        )

        if value is None:
            return None

        if isinstance(value, bool):
            self.add_error(
                field_name,
                f"{field_name} must be an integer.",
            )
            return None

        try:
            converted = int(value)
        except (TypeError, ValueError):
            self.add_error(
                field_name,
                f"{field_name} must be a valid integer.",
            )
            return None

        if minimum is not None and converted < minimum:
            self.add_error(
                field_name,
                f"{field_name} must be at least {minimum}.",
            )

        if maximum is not None and converted > maximum:
            self.add_error(
                field_name,
                f"{field_name} cannot be greater than {maximum}.",
            )

        return converted

    def number(
        self,
        field_name: str,
        *,
        required: bool = False,
        minimum: float | None = None,
        maximum: float | None = None,
        default: float | None = None,
    ) -> float | None:
        value = self.raw(
            field_name,
            required=required,
            default=default,
        )

        if value is None:
            return None

        if isinstance(value, bool):
            self.add_error(
                field_name,
                f"{field_name} must be a number.",
            )
            return None

        try:
            converted = float(value)
        except (TypeError, ValueError):
            self.add_error(
                field_name,
                f"{field_name} must be a valid number.",
            )
            return None

        if minimum is not None and converted < minimum:
            self.add_error(
                field_name,
                f"{field_name} must be at least {minimum}.",
            )

        if maximum is not None and converted > maximum:
            self.add_error(
                field_name,
                f"{field_name} cannot be greater than {maximum}.",
            )

        return converted

    def boolean(
        self,
        field_name: str,
        *,
        required: bool = False,
        default: bool | None = None,
    ) -> bool | None:
        value = self.raw(
            field_name,
            required=required,
            default=default,
        )

        if value is None:
            return None

        if isinstance(value, bool):
            return value

        if isinstance(value, str):
            normalized = value.strip().lower()

            if normalized in {"true", "1", "yes", "on"}:
                return True

            if normalized in {"false", "0", "no", "off"}:
                return False

        if isinstance(value, int) and value in {0, 1}:
            return bool(value)

        self.add_error(
            field_name,
            f"{field_name} must be true or false.",
        )

        return None

    def choice(
        self,
        field_name: str,
        choices: Iterable[Any],
        *,
        required: bool = False,
        default: Any = None,
        case_sensitive: bool = True,
    ) -> Any:
        value = self.raw(
            field_name,
            required=required,
            default=default,
        )

        if value is None:
            return None

        allowed_choices = list(choices)

        if case_sensitive:
            is_valid = value in allowed_choices
        else:
            normalized_choices = {
                str(choice).lower(): choice
                for choice in allowed_choices
            }

            normalized_value = str(value).lower()
            is_valid = normalized_value in normalized_choices

            if is_valid:
                value = normalized_choices[normalized_value]

        if not is_valid:
            self.add_error(
                field_name,
                (
                    f"{field_name} must be one of: "
                    f"{', '.join(map(str, allowed_choices))}."
                ),
            )

            return None

        return value

    def email(
        self,
        field_name: str,
        *,
        required: bool = False,
        max_length: int = 255,
    ) -> str | None:
        value = self.string(
            field_name,
            required=required,
            max_length=max_length,
        )

        if value is None:
            return None

        normalized = value.lower()

        if not EMAIL_PATTERN.fullmatch(normalized):
            self.add_error(
                field_name,
                f"{field_name} must be a valid email address.",
            )
            return None

        return normalized

    def date(
        self,
        field_name: str,
        *,
        required: bool = False,
        default: date | None = None,
    ) -> date | None:
        value = self.raw(
            field_name,
            required=required,
            default=default,
        )

        if value is None:
            return None

        if isinstance(value, datetime):
            return value.date()

        if isinstance(value, date):
            return value

        if not isinstance(value, str):
            self.add_error(
                field_name,
                (
                    f"{field_name} must use the "
                    f"YYYY-MM-DD date format."
                ),
            )
            return None

        try:
            return date.fromisoformat(
                value.strip(),
            )
        except ValueError:
            self.add_error(
                field_name,
                (
                    f"{field_name} must use the "
                    f"YYYY-MM-DD date format."
                ),
            )

            return None

    def list(
        self,
        field_name: str,
        *,
        required: bool = False,
        allow_empty: bool = True,
        minimum_items: int | None = None,
        maximum_items: int | None = None,
    ) -> list[Any] | None:
        value = self.raw(
            field_name,
            required=required,
        )

        if value is None:
            return None

        if not isinstance(value, list):
            self.add_error(
                field_name,
                f"{field_name} must be a list.",
            )
            return None

        if not allow_empty and not value:
            self.add_error(
                field_name,
                f"{field_name} cannot be empty.",
            )

        if minimum_items is not None and len(value) < minimum_items:
            self.add_error(
                field_name,
                (
                    f"{field_name} must contain at least "
                    f"{minimum_items} items."
                ),
            )

        if maximum_items is not None and len(value) > maximum_items:
            self.add_error(
                field_name,
                (
                    f"{field_name} cannot contain more than "
                    f"{maximum_items} items."
                ),
            )

        return value

    def reject_unknown_fields(
        self,
        allowed_fields: Iterable[str],
    ) -> None:
        allowed = set(allowed_fields)
        unknown = sorted(
            set(self.payload.keys()) - allowed
        )

        if unknown:
            self.add_error(
                "unknown_fields",
                (
                    "Unknown fields were submitted: "
                    + ", ".join(unknown)
                ),
            )

    def raise_if_invalid(
        self,
        message: str = "The submitted data is invalid.",
    ) -> None:
        if self.errors:
            raise ValidationError(
                message=message,
                errors=self.errors,
            )