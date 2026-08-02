from __future__ import annotations

from typing import Any

from sqlalchemy import Column

from app.models.core.player import Player


PROTECTED_PLAYER_COLUMNS = {
    "id",
    "user_id",
    "owner_id",
    "created_by_user_id",
    "updated_by_user_id",
    "deleted_by_user_id",
    "created_at",
    "updated_at",
    "deleted_at",
    "password_hash",
}

READ_ONLY_STATISTIC_COLUMNS = {
    "matches",
    "matches_played",
    "innings",
    "runs",
    "total_runs",
    "wickets",
    "total_wickets",
    "catches",
    "stumpings",
    "highest_score",
    "best_bowling",
    "batting_average",
    "bowling_average",
    "batting_strike_rate",
    "bowling_strike_rate",
    "economy_rate",
}


PLAYER_FIELD_ALIASES: dict[str, tuple[str, ...]] = {
    "name": (
        "full_name",
        "name",
    ),
    "full_name": (
        "full_name",
        "name",
    ),
    "display_name": (
        "display_name",
        "short_name",
    ),
    "dob": (
        "date_of_birth",
        "dob",
        "birth_date",
    ),
    "date_of_birth": (
        "date_of_birth",
        "dob",
        "birth_date",
    ),
    "role_id": (
        "role_id",
        "player_role_id",
    ),
    "player_role_id": (
        "player_role_id",
        "role_id",
    ),
    "status_id": (
        "status_id",
        "player_status_id",
    ),
    "player_status_id": (
        "player_status_id",
        "status_id",
    ),
    "type_id": (
        "player_type_id",
        "type_id",
    ),
    "player_type_id": (
        "player_type_id",
        "type_id",
    ),
    "batting_style_id": (
        "batting_style_id",
        "batting_hand_id",
    ),
    "bowling_style_id": (
        "bowling_style_id",
        "bowling_type_id",
    ),
    "bowling_type_id": (
        "bowling_type_id",
        "bowling_style_id",
    ),
    "jersey_no": (
        "jersey_number",
        "jersey_no",
    ),
    "jersey_number": (
        "jersey_number",
        "jersey_no",
    ),
    "phone_number": (
        "phone",
        "phone_number",
        "mobile_number",
    ),
    "phone": (
        "phone",
        "phone_number",
        "mobile_number",
    ),
    "height": (
        "height_cm",
        "height",
    ),
    "height_cm": (
        "height_cm",
        "height",
    ),
    "weight": (
        "weight_kg",
        "weight",
    ),
    "weight_kg": (
        "weight_kg",
        "weight",
    ),
    "photo": (
        "photo_url",
        "profile_image_url",
        "image_url",
        "photo",
    ),
    "photo_url": (
        "photo_url",
        "profile_image_url",
        "image_url",
        "photo",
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


def player_columns() -> dict[str, Column[Any]]:
    """
    Return Player database columns by their actual names.
    """

    return {
        column.name: column
        for column in Player.__table__.columns
    }


def player_column_names() -> set[str]:
    return set(player_columns())


def resolve_player_field(
    field_name: str,
) -> str | None:
    """
    Convert an API field or alias into the actual Player column name.
    """

    columns = player_column_names()

    if field_name in columns:
        return field_name

    candidates = PLAYER_FIELD_ALIASES.get(
        field_name,
        (),
    )

    for candidate in candidates:
        if candidate in columns:
            return candidate

    return None


def get_player_owner_column_name() -> str:
    """
    Find the Player column that identifies its owning user.
    """

    columns = player_column_names()

    for candidate in (
        "user_id",
        "owner_id",
        "created_by_user_id",
    ):
        if candidate in columns:
            return candidate

    raise RuntimeError(
        "The Player model has no supported user ownership column. "
        "Expected user_id, owner_id, or created_by_user_id."
    )


def editable_player_columns() -> dict[str, Column[Any]]:
    """
    Return columns that may be modified through the Player API.
    """

    owner_column = get_player_owner_column_name()

    protected = {
        *PROTECTED_PLAYER_COLUMNS,
        *READ_ONLY_STATISTIC_COLUMNS,
        owner_column,
    }

    editable: dict[str, Column[Any]] = {}

    for column in Player.__table__.columns:
        if column.primary_key:
            continue

        if column.name in protected:
            continue

        if column.name.endswith("_by_user_id"):
            continue

        editable[column.name] = column

    return editable


def required_player_create_columns() -> dict[str, Column[Any]]:
    """
    Return editable columns that are required when creating a Player.
    """

    required: dict[str, Column[Any]] = {}

    for name, column in editable_player_columns().items():
        has_default = (
            column.default is not None
            or column.server_default is not None
        )

        if (
            not column.nullable
            and not has_default
        ):
            required[name] = column

    return required