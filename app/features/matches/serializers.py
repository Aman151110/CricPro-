from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from app.models.core import CricketMatch


def _serialize_value(value: Any) -> Any:
    if isinstance(value, datetime):
        return value.isoformat()

    if isinstance(value, date):
        return value.isoformat()

    if isinstance(value, Decimal):
        return float(value)

    return value


def serialize_match(
    match: CricketMatch,
) -> dict[str, Any]:
    """
    Serialize a CricketMatch without traversing relationships.
    """

    result: dict[str, Any] = {}

    for column in CricketMatch.__table__.columns:
        name = column.name

        result[name] = _serialize_value(
            getattr(match, name)
        )

    return result


def serialize_matches(
    matches: list[CricketMatch],
) -> list[dict[str, Any]]:
    return [
        serialize_match(match)
        for match in matches
    ]