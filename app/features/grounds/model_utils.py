from __future__ import annotations

from typing import Any

from sqlalchemy import Column

from app.models.core.ground import Ground


PROTECTED_GROUND_COLUMNS = {
    "id",
    "user_id",
    "owner_id",
    "created_by_user_id",
    "updated_by_user_id",
    "deleted_by_user_id",
    "created_at",
    "updated_at",
    "deleted_at",
}

READ_ONLY_GROUND_STATISTIC_COLUMNS = {
    "matches",
    "matches_played",
    "total_matches",
    "average_first_innings_score",
    "highest_total",
    "lowest_total",
    "total_runs",
    "total_wickets",
}


GROUND_FIELD_ALIASES: dict[str, tuple[str, ...]] = {
    "name": (
        "name",
        "ground_name",
        "full_name",
    ),
    "ground_name": (
        "ground_name",
        "name",
        "full_name",
    ),
    "short_name": (
        "short_name",
        "display_name",
        "abbreviation",
    ),
    "code": (
        "code",
        "ground_code",
    ),
    "ground_code": (
        "ground_code",
        "code",
    ),
    "type_id": (
        "ground_type_id",
        "type_id",
    ),
    "ground_type_id": (
        "ground_type_id",
        "type_id",
    ),
    "pitch_id": (
        "pitch_type_id",
        "pitch_id",
    ),
    "pitch_type_id": (
        "pitch_type_id",
        "pitch_id",
    ),
    "capacity": (
        "capacity",
        "seating_capacity",
    ),
    "seating_capacity": (
        "seating_capacity",
        "capacity",
    ),
    "established_year": (
        "established_year",
        "founded_year",
        "year_established",
    ),
    "founded_year": (
        "founded_year",
        "established_year",
        "year_established",
    ),
    "image": (
        "image_url",
        "photo_url",
        "ground_image_url",
        "image",
    ),
    "image_url": (
        "image_url",
        "photo_url",
        "ground_image_url",
        "image",
    ),
    "photo_url": (
        "photo_url",
        "image_url",
        "ground_image_url",
    ),
    "boundary": (
        "boundary_length",
        "boundary_size",
        "boundary",
    ),
    "boundary_length": (
        "boundary_length",
        "boundary_size",
        "boundary",
    ),
    "postal_code": (
        "postal_code",
        "pincode",
        "zip_code",
    ),
    "pincode": (
        "pincode",
        "postal_code",
        "zip_code",
    ),
}


def ground_columns() -> dict[str, Column[Any]]:
    """
    Return every Ground database column by its real column name.
    """

    return {
        column.name: column
        for column in Ground.__table__.columns
    }


def ground_column_names() -> set[str]:
    return set(ground_columns())


def resolve_ground_field(
    field_name: str,
) -> str | None:
    """
    Convert an API alias into the actual Ground column name.
    """

    columns = ground_column_names()

    if field_name in columns:
        return field_name

    candidates = GROUND_FIELD_ALIASES.get(
        field_name,
        (),
    )

    for candidate in candidates:
        if candidate in columns:
            return candidate

    return None


def get_ground_owner_column_name() -> str:
    """
    Find the column that links a Ground to its owning user.
    """

    columns = ground_column_names()

    for candidate in (
        "user_id",
        "owner_id",
        "created_by_user_id",
    ):
        if candidate in columns:
            return candidate

    raise RuntimeError(
        "The Ground model has no supported ownership column. "
        "Expected user_id, owner_id, or created_by_user_id."
    )


def editable_ground_columns() -> dict[str, Column[Any]]:
    """
    Return Ground columns that may be changed through the API.
    """

    owner_column = get_ground_owner_column_name()

    protected_columns = {
        *PROTECTED_GROUND_COLUMNS,
        *READ_ONLY_GROUND_STATISTIC_COLUMNS,
        owner_column,
    }

    editable: dict[str, Column[Any]] = {}

    for column in Ground.__table__.columns:
        if column.primary_key:
            continue

        if column.name in protected_columns:
            continue

        if column.name.endswith("_by_user_id"):
            continue

        editable[column.name] = column

    return editable


def required_ground_create_columns() -> dict[str, Column[Any]]:
    """
    Return editable Ground fields required during creation.
    """

    required: dict[str, Column[Any]] = {}

    for name, column in editable_ground_columns().items():
        has_default = (
            column.default is not None
            or column.server_default is not None
        )

        if not column.nullable and not has_default:
            required[name] = column

    return required


__all__ = [
    "Ground",
    "editable_ground_columns",
    "get_ground_owner_column_name",
    "ground_column_names",
    "ground_columns",
    "required_ground_create_columns",
    "resolve_ground_field",
]