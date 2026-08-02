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
from app.features.players.model_utils import (
    editable_player_columns,
    required_player_create_columns,
    resolve_player_field,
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


def _parse_boolean(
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


def _parse_integer(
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
        parsed = int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must be a valid integer."
                ]
            }
        ) from exc

    return parsed


def _parse_number(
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
        parsed = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError) as exc:
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must be a valid number."
                ]
            }
        ) from exc

    return float(parsed)


def _parse_date(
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
        parsed = date.fromisoformat(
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

    return parsed


def _parse_datetime(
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
                    f"{field_name} must be a valid ISO datetime."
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
                    f"{field_name} must be a valid ISO datetime."
                ]
            }
        ) from exc


def _validate_field_value(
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

    if isinstance(
        column_type,
        Boolean,
    ):
        return _parse_boolean(
            value,
            field_name=field_name,
        )

    if isinstance(
        column_type,
        INTEGER_TYPES,
    ):
        parsed = _parse_integer(
            value,
            field_name=field_name,
        )

        if (
            field_name == "age"
            and not 1 <= parsed <= 120
        ):
            raise ValidationError(
                errors={
                    field_name: [
                        "age must be between 1 and 120."
                    ]
                }
            )

        if field_name.endswith("_id") and parsed <= 0:
            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} must be greater than zero."
                    ]
                }
            )

        if field_name in {
            "jersey_number",
            "jersey_no",
        } and not 0 <= parsed <= 999:
            raise ValidationError(
                errors={
                    field_name: [
                        (
                            f"{field_name} must be between "
                            "0 and 999."
                        )
                    ]
                }
            )

        return parsed

    if isinstance(
        column_type,
        NUMBER_TYPES,
    ):
        parsed = _parse_number(
            value,
            field_name=field_name,
        )

        if field_name in {
            "height",
            "height_cm",
            "weight",
            "weight_kg",
        } and parsed <= 0:
            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} must be greater than zero."
                    ]
                }
            )

        return parsed

    if isinstance(
        column_type,
        DateTime,
    ):
        return _parse_datetime(
            value,
            field_name=field_name,
        )

    if isinstance(
        column_type,
        Date,
    ):
        parsed = _parse_date(
            value,
            field_name=field_name,
        )

        if field_name in {
            "date_of_birth",
            "dob",
            "birth_date",
        } and parsed > date.today():
            raise ValidationError(
                errors={
                    field_name: [
                        "Date of birth cannot be in the future."
                    ]
                }
            )

        return parsed

    if isinstance(
        column_type,
        STRING_TYPES,
    ):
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

    if isinstance(
        column_type,
        JSON,
    ):
        if not isinstance(
            value,
            (
                dict,
                list,
                str,
                int,
                float,
                bool,
            ),
        ):
            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} contains an invalid JSON value."
                    ]
                }
            )

        return value

    return value


def _normalize_player_payload(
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
            message="The JSON request body must be an object.",
            errors={
                "body": [
                    "Expected a JSON object."
                ]
            },
        )

    if not payload:
        raise ValidationError(
            errors={
                "body": [
                    "At least one player field is required."
                ]
            }
        )

    editable = editable_player_columns()

    normalized: dict[str, Any] = {}
    errors: dict[str, list[str]] = {}

    for supplied_name, supplied_value in payload.items():
        actual_name = resolve_player_field(
            supplied_name
        )

        if (
            actual_name is None
            or actual_name not in editable
        ):
            errors.setdefault(
                supplied_name,
                [],
            ).append(
                f"'{supplied_name}' is not an editable player field."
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
                _validate_field_value(
                    field_name=actual_name,
                    value=supplied_value,
                    column=editable[actual_name],
                )
            )
        except ValidationError as exc:
            if isinstance(
                exc.errors,
                dict,
            ):
                for key, messages in exc.errors.items():
                    errors.setdefault(
                        key,
                        [],
                    ).extend(messages)
            else:
                errors.setdefault(
                    actual_name,
                    [],
                ).append(exc.message)

    if not partial:
        required = required_player_create_columns()

        for field_name in required:
            if field_name not in normalized:
                errors.setdefault(
                    field_name,
                    [],
                ).append(
                    f"{field_name} is required."
                )

    if errors:
        raise ValidationError(
            message="The submitted player data is invalid.",
            errors=errors,
        )

    return normalized


def validate_create_player_payload(
    payload: Mapping[str, Any] | None,
) -> dict[str, Any]:
    return _normalize_player_payload(
        payload,
        partial=False,
    )


def validate_update_player_payload(
    payload: Mapping[str, Any] | None,
) -> dict[str, Any]:
    return _normalize_player_payload(
        payload,
        partial=True,
    )


def validate_player_list_query(
    query: Mapping[str, Any],
) -> dict[str, Any]:
    accepted_control_fields = {
        "page",
        "per_page",
        "search",
        "sort_by",
        "sort_order",
        "include_inactive",
    }

    editable = editable_player_columns()

    result: dict[str, Any] = {
        "search": None,
        "sort_by": None,
        "sort_order": "asc",
        "include_inactive": False,
        "filters": {},
    }

    errors: dict[str, list[str]] = {}

    for supplied_name, supplied_value in query.items():
        if supplied_name in {
            "page",
            "per_page",
        }:
            continue

        if supplied_name == "search":
            search = str(
                supplied_value
            ).strip()

            if len(search) > 150:
                errors.setdefault(
                    "search",
                    [],
                ).append(
                    "search cannot contain more than 150 characters."
                )
            elif search:
                result["search"] = search

            continue

        if supplied_name == "include_inactive":
            try:
                result["include_inactive"] = (
                    _parse_boolean(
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
            actual_name = resolve_player_field(
                str(supplied_value).strip()
            )

            if actual_name is None:
                errors.setdefault(
                    "sort_by",
                    [],
                ).append(
                    "sort_by is not a valid Player column."
                )
            else:
                result["sort_by"] = actual_name

            continue

        actual_name = resolve_player_field(
            supplied_name
        )

        if (
            supplied_name not in accepted_control_fields
            and (
                actual_name is None
                or actual_name not in editable
            )
        ):
            errors.setdefault(
                supplied_name,
                [],
            ).append(
                f"Unknown player filter '{supplied_name}'."
            )
            continue

        if actual_name is None:
            continue

        column = editable[actual_name]

        try:
            result["filters"][actual_name] = (
                _validate_field_value(
                    field_name=actual_name,
                    value=supplied_value,
                    column=column,
                )
            )
        except ValidationError as exc:
            if isinstance(
                exc.errors,
                dict,
            ):
                errors.update(
                    exc.errors
                )

    if errors:
        raise ValidationError(
            message="The player filters are invalid.",
            errors=errors,
        )

    return result