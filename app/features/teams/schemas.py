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
from app.features.teams.model_utils import (
    editable_membership_columns,
    editable_team_columns,
    required_membership_create_columns,
    required_team_create_columns,
    resolve_membership_field,
    resolve_team_field,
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

    if isinstance(value, int) and value in {0, 1}:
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

        if field_name.endswith("_id") and parsed <= 0:
            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} must be greater than zero."
                    ]
                }
            )

        if field_name in {
            "founded_year",
            "established_year",
            "year_founded",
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

        if field_name in {
            "jersey_number",
            "jersey_no",
            "squad_number",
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

    if isinstance(column_type, NUMBER_TYPES):
        return parse_number(
            value,
            field_name=field_name,
        )

    if isinstance(column_type, DateTime):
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

    if isinstance(column_type, Date):
        if isinstance(value, datetime):
            return value.date()

        if isinstance(value, date):
            return value

        if not isinstance(value, str):
            raise ValidationError(
                errors={
                    field_name: [
                        f"{field_name} must use YYYY-MM-DD."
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
                        f"{field_name} must use YYYY-MM-DD."
                    ]
                }
            ) from exc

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


def normalize_payload(
    payload: Mapping[str, Any] | None,
    *,
    editable_columns: dict[str, Any],
    required_columns: dict[str, Any],
    resolver: Any,
    partial: bool,
    resource_name: str,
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
                    f"At least one {resource_name} field is required."
                ]
            }
        )

    normalized: dict[str, Any] = {}
    errors: dict[str, list[str]] = {}

    for supplied_name, supplied_value in payload.items():
        actual_name = resolver(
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
                f"'{supplied_name}' is not an editable field."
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
            message=(
                f"The submitted {resource_name} data is invalid."
            ),
            errors=errors,
        )

    return normalized


def validate_create_team_payload(
    payload: Mapping[str, Any] | None,
) -> dict[str, Any]:
    return normalize_payload(
        payload,
        editable_columns=editable_team_columns(),
        required_columns=required_team_create_columns(),
        resolver=resolve_team_field,
        partial=False,
        resource_name="team",
    )


def validate_update_team_payload(
    payload: Mapping[str, Any] | None,
) -> dict[str, Any]:
    return normalize_payload(
        payload,
        editable_columns=editable_team_columns(),
        required_columns={},
        resolver=resolve_team_field,
        partial=True,
        resource_name="team",
    )


def validate_add_team_player_payload(
    payload: Mapping[str, Any] | None,
) -> dict[str, Any]:
    if payload is None or not isinstance(payload, Mapping):
        raise ValidationError(
            errors={
                "body": [
                    "A JSON object is required."
                ]
            }
        )

    player_id = parse_integer(
        payload.get("player_id"),
        field_name="player_id",
    )

    if player_id <= 0:
        raise ValidationError(
            errors={
                "player_id": [
                    "player_id must be greater than zero."
                ]
            }
        )

    membership_payload = {
        key: value
        for key, value in payload.items()
        if key != "player_id"
    }

    if membership_payload:
        membership_data = normalize_payload(
            membership_payload,
            editable_columns=editable_membership_columns(),
            required_columns=required_membership_create_columns(),
            resolver=resolve_membership_field,
            partial=False,
            resource_name="team membership",
        )
    else:
        missing_required = (
            required_membership_create_columns()
        )

        if missing_required:
            raise ValidationError(
                errors={
                    name: [
                        f"{name} is required."
                    ]
                    for name in missing_required
                }
            )

        membership_data = {}

    return {
        "player_id": player_id,
        "membership": membership_data,
    }


def validate_update_team_player_payload(
    payload: Mapping[str, Any] | None,
) -> dict[str, Any]:
    return normalize_payload(
        payload,
        editable_columns=editable_membership_columns(),
        required_columns={},
        resolver=resolve_membership_field,
        partial=True,
        resource_name="team membership",
    )


def validate_team_list_query(
    query: Mapping[str, Any],
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "search": None,
        "sort_by": None,
        "sort_order": "asc",
        "include_inactive": False,
        "filters": {},
    }

    editable = editable_team_columns()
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
                    "search cannot exceed 150 characters."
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
            actual_name = resolve_team_field(
                str(supplied_value).strip()
            )

            if actual_name is None:
                errors.setdefault(
                    "sort_by",
                    [],
                ).append(
                    "sort_by is not a valid Team field."
                )
            else:
                result["sort_by"] = actual_name

            continue

        actual_name = resolve_team_field(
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
                f"Unknown team filter '{supplied_name}'."
            )
            continue

        try:
            result["filters"][actual_name] = (
                validate_column_value(
                    field_name=actual_name,
                    value=supplied_value,
                    column=editable[actual_name],
                )
            )
        except ValidationError as exc:
            errors.update(
                exc.errors or {}
            )

    if errors:
        raise ValidationError(
            message="The team filters are invalid.",
            errors=errors,
        )

    return result