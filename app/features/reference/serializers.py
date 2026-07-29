from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import UUID


def serialize_reference_value(value: Any) -> Any:
    """
    Convert database values into JSON-compatible values.
    """

    if value is None:
        return None

    if isinstance(value, Enum):
        return value.value

    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, UUID):
        return str(value)

    return value


def _get_reference_label(record: Any) -> str:
    for attribute_name in (
        "name",
        "label",
        "short_name",
        "code",
    ):
        value = getattr(
            record,
            attribute_name,
            None,
        )

        if value not in (None, ""):
            return str(value)

    return str(getattr(record, "id", ""))


def _get_reference_value(record: Any) -> Any:
    code = getattr(record, "code", None)

    if code not in (None, ""):
        return code

    return getattr(record, "id", None)


def serialize_reference_record(
    record: Any,
) -> dict[str, Any]:
    """
    Serialize all actual columns from a reference model.

    The response also contains `value` and `label`, making it directly
    usable by frontend select and combobox components.
    """

    result: dict[str, Any] = {
        "value": serialize_reference_value(
            _get_reference_value(record)
        ),
        "label": _get_reference_label(record),
    }

    for column in record.__table__.columns:
        result[column.name] = serialize_reference_value(
            getattr(record, column.name)
        )

    return result