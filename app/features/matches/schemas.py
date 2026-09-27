from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from sqlalchemy.sql.sqltypes import (
    Boolean,
    Date,
    DateTime,
    Float,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
)

from .model_utils import (
    editable_match_columns,
    required_match_create_columns,
)


class MatchValidationError(ValueError):
    """
    Raised when Match API input is invalid.
    """

    def __init__(self, errors: dict[str, list[str]]):
        self.errors = errors
        super().__init__("Match validation failed.")


def _parse_datetime(value: Any) -> datetime:
    if not isinstance(value, str):
        raise ValueError("Expected an ISO-8601 datetime string.")

    normalized = value.strip()

    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"

    try:
        return datetime.fromisoformat(normalized)
    except ValueError as exc:
        raise ValueError(
            "Expected an ISO-8601 datetime string."
        ) from exc


def _parse_date(value: Any) -> date:
    if not isinstance(value, str):
        raise ValueError("Expected an ISO-8601 date string.")

    try:
        return date.fromisoformat(value.strip())
    except ValueError as exc:
        raise ValueError(
            "Expected an ISO-8601 date string."
        ) from exc


def _parse_boolean(value: Any) -> bool:
    if isinstance(value, bool):
        return value

    if isinstance(value, str):
        normalized = value.strip().lower()

        if normalized in {"true", "1", "yes"}:
            return True

        if normalized in {"false", "0", "no"}:
            return False

    raise ValueError("Expected a boolean value.")


def _coerce_value(column: Any, value: Any) -> Any:
    """
    Convert JSON values into values suitable for SQLAlchemy columns.
    """

    if value is None:
        if not column.nullable:
            raise ValueError("This field cannot be null.")

        return None

    column_type = column.type

    if isinstance(column_type, Boolean):
        return _parse_boolean(value)

    if isinstance(column_type, DateTime):
        return _parse_datetime(value)

    if isinstance(column_type, Date):
        return _parse_date(value)

    if isinstance(
        column_type,
        (
            Integer,
            SmallInteger,
        ),
    ):
        if isinstance(value, bool):
            raise ValueError("Expected an integer.")

        if isinstance(value, int):
            return value

        if isinstance(value, str):
            try:
                return int(value.strip())
            except ValueError as exc:
                raise ValueError(
                    "Expected an integer."
                ) from exc

        raise ValueError("Expected an integer.")

    if isinstance(
        column_type,
        (
            Numeric,
            Float,
        ),
    ):
        if isinstance(value, bool):
            raise ValueError("Expected a numeric value.")

        try:
            return Decimal(str(value))
        except Exception as exc:
            raise ValueError(
                "Expected a numeric value."
            ) from exc

    if isinstance(
        column_type,
        (
            String,
            Text,
        ),
    ):
        if not isinstance(value, str):
            raise ValueError("Expected a string.")

        return value.strip()

    return value


def validate_match_payload(
    payload: Any,
    *,
    partial: bool = False,
) -> dict[str, Any]:
    """
    Validate and normalize a Match API payload.

    When partial=False, all model-required fields must be present.

    When partial=True, only supplied fields are validated.
    """

    if not isinstance(payload, dict):
        raise MatchValidationError(
            {
                "payload": [
                    "Request body must be a JSON object."
                ]
            }
        )

    editable = editable_match_columns()

    errors: dict[str, list[str]] = {}

    unknown_fields = sorted(
        set(payload.keys()) - set(editable.keys())
    )

    if unknown_fields:
        errors["unknown_fields"] = [
            f"Unknown field: {field}"
            for field in unknown_fields
        ]

    if not partial:
        required = required_match_create_columns()

        for name in required:
            if name not in payload:
                errors.setdefault(name, []).append(
                    "This field is required."
                )

    cleaned: dict[str, Any] = {}

    for name, value in payload.items():
        column = editable.get(name)

        if column is None:
            continue

        try:
            cleaned[name] = _coerce_value(
                column,
                value,
            )
        except ValueError as exc:
            errors.setdefault(name, []).append(
                str(exc)
            )

    if errors:
        raise MatchValidationError(errors)

    if partial and not cleaned:
        raise MatchValidationError(
            {
                "payload": [
                    "At least one editable field is required."
                ]
            }
        )

    return cleaned