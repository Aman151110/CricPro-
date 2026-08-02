from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import UUID

from app.features.players.model_utils import (
    get_player_owner_column_name,
)


def serialize_value(
    value: Any,
) -> Any:
    if value is None:
        return None

    if isinstance(value, Enum):
        return value.value

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, (date, datetime)):
        return value.isoformat()

    if isinstance(value, UUID):
        return str(value)

    return value


def _serialize_reference(
    record: Any,
) -> dict[str, Any]:
    result: dict[str, Any] = {}

    for field_name in (
        "id",
        "code",
        "name",
        "short_name",
        "label",
        "description",
        "is_active",
    ):
        if hasattr(
            record,
            field_name,
        ):
            result[field_name] = (
                serialize_value(
                    getattr(
                        record,
                        field_name,
                    )
                )
            )

    return result


def _calculate_age(
    birth_date: date | None,
) -> int | None:
    if birth_date is None:
        return None

    today = date.today()

    return (
        today.year
        - birth_date.year
        - (
            (
                today.month,
                today.day,
            )
            < (
                birth_date.month,
                birth_date.day,
            )
        )
    )


def serialize_player(
    player: Any,
) -> dict[str, Any]:
    """
    Serialize a Player without exposing its owner identifier.
    """

    owner_column = get_player_owner_column_name()

    result: dict[str, Any] = {}

    for column in player.__table__.columns:
        if column.name == owner_column:
            continue

        result[column.name] = serialize_value(
            getattr(
                player,
                column.name,
            )
        )

    birth_date = None

    for field_name in (
        "date_of_birth",
        "dob",
        "birth_date",
    ):
        if hasattr(
            player,
            field_name,
        ):
            birth_date = getattr(
                player,
                field_name,
            )
            break

    if (
        birth_date is not None
        and "age" not in result
    ):
        result["age"] = _calculate_age(
            birth_date
        )

    references: dict[str, Any] = {}

    for relationship in player.__mapper__.relationships:
        if relationship.uselist:
            continue

        if relationship.key == "user":
            continue

        target_class = relationship.mapper.class_
        target_columns = {
            column.name
            for column in target_class.__table__.columns
        }

        if not target_columns.intersection(
            {
                "code",
                "name",
                "short_name",
                "label",
            }
        ):
            continue

        related_record = getattr(
            player,
            relationship.key,
            None,
        )

        if related_record is None:
            continue

        references[relationship.key] = (
            _serialize_reference(
                related_record
            )
        )

    if references:
        result["references"] = references

    return result