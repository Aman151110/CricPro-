from __future__ import annotations

from typing import Any

from sqlalchemy import Column

from app.models import Tournament


PROTECTED_TOURNAMENT_COLUMNS = {
    "id",
    "user_id",
    "created_at",
    "updated_at",
    "deleted_at",
    "deleted_by_user_id",
}


TOURNAMENT_SORTABLE_COLUMNS = {
    "id",
    "name",
    "short_name",
    "country",
    "organizer_name",
    "competition_type_id",
    "tournament_type_id",
    "is_active",
    "created_at",
    "updated_at",
}


def tournament_columns() -> dict[str, Column[Any]]:
    return {
        column.name: column
        for column in Tournament.__table__.columns
    }


def tournament_column_names() -> set[str]:
    return set(tournament_columns())


def get_tournament_owner_column_name() -> str:
    columns = tournament_column_names()

    for candidate in (
        "user_id",
        "owner_id",
        "created_by_user_id",
    ):
        if candidate in columns:
            return candidate

    raise RuntimeError(
        "Tournament model has no supported ownership column. "
        "Expected user_id, owner_id, or created_by_user_id."
    )


def editable_tournament_columns() -> dict[str, Column[Any]]:
    owner_column = get_tournament_owner_column_name()

    protected = {
        *PROTECTED_TOURNAMENT_COLUMNS,
        owner_column,
    }

    result: dict[str, Column[Any]] = {}

    for column in Tournament.__table__.columns:
        if column.primary_key:
            continue

        if column.name in protected:
            continue

        if column.name.endswith("_by_user_id"):
            continue

        result[column.name] = column

    return result


def required_tournament_create_columns() -> dict[str, Column[Any]]:
    result: dict[str, Column[Any]] = {}

    for name, column in editable_tournament_columns().items():
        has_default = (
            column.default is not None
            or column.server_default is not None
        )

        if not column.nullable and not has_default:
            result[name] = column

    return result


def get_tournament_sort_column(
    sort_by: str,
):
    if sort_by not in TOURNAMENT_SORTABLE_COLUMNS:
        raise ValueError(
            f"Unsupported tournament sort field: {sort_by}"
        )

    return getattr(Tournament, sort_by)