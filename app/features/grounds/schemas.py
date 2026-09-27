from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Any, Mapping

from sqlalchemy import (
    BigInteger,
    Boolean,
    Date,
    DateTime,
    Float,
    Integer,
    JSON,
    Numeric,
    SmallInteger,
    String,
    Text,
)

from app.common import ValidationError
from app.features.grounds.model_utils import (
    editable_ground_columns,
    required_ground_create_columns,
    resolve_ground_field,
)


INTEGER_TYPES = (
    Integer,
    SmallInteger,
    BigInteger,
)

NUMBER_TYPES = (
    Numeric,
    Float,
)

STRING_TYPES = (
    String,
    Text,
)


def parse_boolean(
    value: Any,
    *,
    field_name: str,
) -> bool:
    if isinstance(value, bool):
        return value

    if isinstance(value, int) and value in {
        0,
        1,
    }:
        return bool(value)

    if isinstance(value, str):
        normalized = value.strip().lower()

        if normalized in {
            "true",
            "1",
            "yes",
            "on",
        }:
            return True

        if normalized in {
            "false",
            "0",
            "no",
            "off",
        }:
            return False

    raise ValidationError(
        errors={
            field_name: [
                f"{field_name} must be true or false."
            ]
        }
    )


def parse_integer(
    value: Any,
    *,
    field_name: str,
) -> int:
    if isinstance(value, bool):
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must be an integer."
                ]
            }
        )

    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must be a valid integer."
                ]
            }
        ) from exc


def parse_number(
    value: Any,
    *,
    field_name: str,
) -> float:
    if isinstance(value, bool):
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must be a number."
                ]
            }
        )

    try:
        return float(
            Decimal(str(value))
        )
    except (
        InvalidOperation,
        TypeError,
        ValueError,
    ) as exc:
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must be a valid number."
                ]
            }
        ) from exc


def parse_date(
    value: Any,
    *,
    field_name: str,
) -> date:
    if isinstance(value, datetime):
        return value.date()

    if isinstance(value, date):
        return value

    if not isinstance(value, str):
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must use YYYY-MM-DD format."
                ]
            }
        )

    try:
        return date.fromisoformat(
            value.strip()
        )
    except ValueError as exc:
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must use YYYY-MM-DD format."
                ]
            }
        ) from exc


def parse_datetime(
    value: Any,
    *,
    field_name: str,
) -> datetime:
    if isinstance(value, datetime):
        return value

    if not isinstance(value, str):
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must be an ISO datetime."
                ]
            }
        )

    try:
        return datetime.fromisoformat(
            value.strip().replace(
                "Z",
                "+00:00",
            )
        )
    except ValueError as exc:
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must be an ISO datetime."
                ]
            }
        ) from exc


def validate_column_value(
    *,
    field_name: str,
    value: Any,
    column: Any,
) -> Any:
    if value is None:
        if not column.nullable:
            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} cannot be null."
                    ]
                }
            )

        return None

    column_type = column.type

    if isinstance(column_type, Boolean):
        return parse_boolean(
            value,
            field_name=field_name,
        )

    if isinstance(column_type, INTEGER_TYPES):
        parsed = parse_integer(
            value,
            field_name=field_name,
        )

        if (
            field_name.endswith("_id")
            and parsed <= 0
        ):
            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} must be greater than zero."
                    ]
                }
            )

        if field_name in {
            "capacity",
            "seating_capacity",
        } and parsed < 0:
            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} cannot be negative."
                    ]
                }
            )

        if field_name in {
            "established_year",
            "founded_year",
            "year_established",
        }:
            current_year = date.today().year

            if parsed < 1700 or parsed > current_year:
                raise ValidationError(
                    errors={
                        field_name: [
                            (
                                f"{field_name} must be between "
                                f"1700 and {current_year}."
                            )
                        ]
                    }
                )

        return parsed

    if isinstance(column_type, NUMBER_TYPES):
        parsed = parse_number(
            value,
            field_name=field_name,
        )

        if field_name in {
            "capacity",
            "seating_capacity",
            "boundary",
            "boundary_length",
            "boundary_size",
        } and parsed < 0:
            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} cannot be negative."
                    ]
                }
            )

        if (
            field_name == "latitude"
            and not -90 <= parsed <= 90
        ):
            raise ValidationError(
                errors={
                    field_name: [
                        "latitude must be between -90 and 90."
                    ]
                }
            )

        if (
            field_name == "longitude"
            and not -180 <= parsed <= 180
        ):
            raise ValidationError(
                errors={
                    field_name: [
                        "longitude must be between -180 and 180."
                    ]
                }
            )

        return parsed

    if isinstance(column_type, DateTime):
        return parse_datetime(
            value,
            field_name=field_name,
        )

    if isinstance(column_type, Date):
        return parse_date(
            value,
            field_name=field_name,
        )

    if isinstance(column_type, STRING_TYPES):
        if not isinstance(value, str):
            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} must be a string."
                    ]
                }
            )

        parsed = value.strip()

        if not parsed:
            if column.nullable:
                return None

            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} cannot be blank."
                    ]
                }
            )

        maximum_length = getattr(
            column_type,
            "length",
            None,
        )

        if (
            maximum_length is not None
            and len(parsed) > maximum_length
        ):
            raise ValidationError(
                errors={
                    field_name: [
                        (
                            f"{field_name} cannot contain more than "
                            f"{maximum_length} characters."
                        )
                    ]
                }
            )

        return parsed

    if isinstance(column_type, JSON):
        return value

    return value


def normalize_ground_payload(
    payload: Mapping[str, Any] | None,
    *,
    partial: bool,
) -> dict[str, Any]:
    if payload is None:
        raise ValidationError(
            message="A JSON request body is required.",
            errors={
                "body": [
                    "Request body cannot be empty."
                ]
            },
        )

    if not isinstance(payload, Mapping):
        raise ValidationError(
            errors={
                "body": [
                    "The request body must be a JSON object."
                ]
            }
        )

    if not payload:
        raise ValidationError(
            errors={
                "body": [
                    "At least one Ground field is required."
                ]
            }
        )

    editable_columns = editable_ground_columns()

    normalized: dict[str, Any] = {}
    errors: dict[str, list[str]] = {}

    for supplied_name, supplied_value in payload.items():
        actual_name = resolve_ground_field(
            supplied_name
        )

        if (
            actual_name is None
            or actual_name not in editable_columns
        ):
            errors.setdefault(
                supplied_name,
                [],
            ).append(
                f"'{supplied_name}' is not an editable Ground field."
            )
            continue

        if actual_name in normalized:
            errors.setdefault(
                supplied_name,
                [],
            ).append(
                (
                    f"Multiple submitted fields map to "
                    f"'{actual_name}'."
                )
            )
            continue

        try:
            normalized[actual_name] = (
                validate_column_value(
                    field_name=actual_name,
                    value=supplied_value,
                    column=editable_columns[actual_name],
                )
            )
        except ValidationError as exc:
            if isinstance(exc.errors, dict):
                for key, messages in exc.errors.items():
                    errors.setdefault(
                        key,
                        [],
                    ).extend(messages)

    if not partial:
        required_columns = (
            required_ground_create_columns()
        )

        for field_name in required_columns:
            if field_name not in normalized:
                errors.setdefault(
                    field_name,
                    [],
                ).append(
                    f"{field_name} is required."
                )

    if errors:
        raise ValidationError(
            message="The submitted Ground data is invalid.",
            errors=errors,
        )

    return normalized


def validate_create_ground_payload(
    payload: Mapping[str, Any] | None,
) -> dict[str, Any]:
    return normalize_ground_payload(
        payload,
        partial=False,
    )


def validate_update_ground_payload(
    payload: Mapping[str, Any] | None,
) -> dict[str, Any]:
    return normalize_ground_payload(
        payload,
        partial=True,
    )


def validate_ground_list_query(
    query: Mapping[str, Any],
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "search": None,
        "sort_by": None,
        "sort_order": "asc",
        "include_inactive": False,
        "filters": {},
    }

    editable_columns = editable_ground_columns()
    errors: dict[str, list[str]] = {}

    for supplied_name, supplied_value in query.items():
        if supplied_name in {
            "page",
            "per_page",
        }:
            continue

        if supplied_name == "search":
            search_text = str(
                supplied_value
            ).strip()

            if len(search_text) > 150:
                errors.setdefault(
                    "search",
                    [],
                ).append(
                    "search cannot contain more than 150 characters."
                )
            elif search_text:
                result["search"] = search_text

            continue

        if supplied_name == "include_inactive":
            try:
                result["include_inactive"] = (
                    parse_boolean(
                        supplied_value,
                        field_name="include_inactive",
                    )
                )
            except ValidationError as exc:
                errors.update(
                    exc.errors or {}
                )

            continue

        if supplied_name == "sort_order":
            sort_order = str(
                supplied_value
            ).strip().lower()

            if sort_order not in {
                "asc",
                "desc",
            }:
                errors.setdefault(
                    "sort_order",
                    [],
                ).append(
                    "sort_order must be asc or desc."
                )
            else:
                result["sort_order"] = sort_order

            continue

        if supplied_name == "sort_by":
            actual_name = resolve_ground_field(
                str(supplied_value).strip()
            )

            if actual_name is None:
                errors.setdefault(
                    "sort_by",
                    [],
                ).append(
                    "sort_by is not a valid Ground field."
                )
            else:
                result["sort_by"] = actual_name

            continue

        actual_name = resolve_ground_field(
            supplied_name
        )

        if (
            actual_name is None
            or actual_name not in editable_columns
        ):
            errors.setdefault(
                supplied_name,
                [],
            ).append(
                f"Unknown Ground filter '{supplied_name}'."
            )
            continue

        try:
            result["filters"][actual_name] = (
                validate_column_value(
                    field_name=actual_name,
                    value=supplied_value,
                    column=editable_columns[actual_name],
                )
            )
        except ValidationError as exc:
            errors.update(
                exc.errors or {}
            )

    if errors:
        raise ValidationError(
            message="The Ground filters are invalid.",
            errors=errors,
        )

    return result