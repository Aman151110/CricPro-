from __future__ import annotations

from typing import Any

from app.models.core import CricketMatch


PROTECTED_MATCH_COLUMNS = {
    "id",
    "user_id",
    "created_at",
    "updated_at",
    "deleted_at",
    "deleted_by_user_id",
}


def get_match_owner_column_name() -> str:
    """
    Return the column used to identify the owner of a match.
    """

    return "user_id"


def get_match_columns() -> dict[str, Any]:
    """
    Return all CricketMatch table columns.
    """

    return {
        column.name: column
        for column in CricketMatch.__table__.columns
    }


def editable_match_columns() -> dict[str, Any]:
    """
    Return columns that API clients are allowed to create/update.

    System-managed and ownership columns are excluded.
    """

    return {
        name: column
        for name, column in get_match_columns().items()
        if name not in PROTECTED_MATCH_COLUMNS
    }


def required_match_create_columns() -> dict[str, Any]:
    """
    Return columns that are required when creating a match.

    A column is considered required when:
      - it is not nullable
      - it has no Python-side default
      - it has no server-side default
      - it is editable by the API
    """

    result: dict[str, Any] = {}

    for name, column in editable_match_columns().items():
        if (
            not column.nullable
            and column.default is None
            and column.server_default is None
        ):
            result[name] = column

    return result


def sortable_match_columns() -> set[str]:
    """
    Return safe columns that may be used for sorting.
    """

    return set(editable_match_columns().keys()) | {
        "id",
        "created_at",
        "updated_at",
    }


def get_match_column(name: str) -> Any | None:
    """
    Return a model column by name.
    """

    return get_match_columns().get(name)