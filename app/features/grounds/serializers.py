from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import UUID

from app.features.grounds.model_utils import (
    get_ground_owner_column_name,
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


def serialize_reference(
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
        if hasattr(record, field_name):
            result[field_name] = serialize_value(
                getattr(
                    record,
                    field_name,
                )
            )

    return result


def serialize_ground(
    ground: Any,
) -> dict[str, Any]:
    """
    Serialize a Ground without exposing its owner ID.
    """

    owner_column = get_ground_owner_column_name()

    result: dict[str, Any] = {}

    for column in ground.__table__.columns:
        if column.name == owner_column:
            continue

        result[column.name] = serialize_value(
            getattr(
                ground,
                column.name,
            )
        )

    references: dict[str, Any] = {}

    for relationship in ground.__mapper__.relationships:
        if relationship.uselist:
            continue

        if relationship.key in {
            "user",
            "owner",
            "created_by_user",
        }:
            continue

        target_columns = {
            column.name
            for column in relationship.mapper.class_.__table__.columns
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
            ground,
            relationship.key,
            None,
        )

        if related_record is not None:
            references[relationship.key] = (
                serialize_reference(
                    related_record
                )
            )

    if references:
        result["references"] = references

    return result