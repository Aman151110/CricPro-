from __future__ import annotations

from typing import Any

from sqlalchemy import Column

from app.models.core.player import Player
from app.models.core.team import Team
from app.models.management.team_player import TeamPlayer


PROTECTED_TEAM_COLUMNS = {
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

READ_ONLY_TEAM_STATISTIC_COLUMNS = {
    "matches",
    "matches_played",
    "matches_won",
    "matches_lost",
    "matches_tied",
    "wins",
    "losses",
    "ties",
    "points",
    "net_run_rate",
    "trophies",
    "total_players",
}


TEAM_FIELD_ALIASES: dict[str, tuple[str, ...]] = {
    "team_name": (
        "name",
        "team_name",
        "full_name",
    ),
    "name": (
        "name",
        "team_name",
        "full_name",
    ),
    "short_name": (
        "short_name",
        "abbreviation",
        "display_name",
    ),
    "abbreviation": (
        "abbreviation",
        "short_name",
        "display_name",
    ),
    "team_code": (
        "code",
        "team_code",
    ),
    "code": (
        "code",
        "team_code",
    ),
    "logo": (
        "logo_url",
        "logo",
        "image_url",
    ),
    "logo_url": (
        "logo_url",
        "logo",
        "image_url",
    ),
    "founded_year": (
        "founded_year",
        "established_year",
        "year_founded",
    ),
    "established_year": (
        "established_year",
        "founded_year",
        "year_founded",
    ),
    "home_ground_id": (
        "home_ground_id",
        "ground_id",
    ),
    "ground_id": (
        "ground_id",
        "home_ground_id",
    ),
    "primary_colour": (
        "primary_color",
        "primary_colour",
    ),
    "secondary_colour": (
        "secondary_color",
        "secondary_colour",
    ),
}


MEMBERSHIP_FIELD_ALIASES: dict[str, tuple[str, ...]] = {
    "jersey_no": (
        "jersey_number",
        "jersey_no",
        "squad_number",
    ),
    "jersey_number": (
        "jersey_number",
        "jersey_no",
        "squad_number",
    ),
    "squad_role": (
        "squad_role",
        "team_role",
        "role",
    ),
    "team_role": (
        "team_role",
        "squad_role",
        "role",
    ),
    "captain": (
        "is_captain",
        "captain",
    ),
    "wicketkeeper": (
        "is_wicketkeeper",
        "is_wicket_keeper",
        "wicketkeeper",
    ),
    "is_wicket_keeper": (
        "is_wicketkeeper",
        "is_wicket_keeper",
    ),
}


def team_columns() -> dict[str, Column[Any]]:
    return {
        column.name: column
        for column in Team.__table__.columns
    }


def team_column_names() -> set[str]:
    return set(team_columns())


def resolve_team_field(
    field_name: str,
) -> str | None:
    columns = team_column_names()

    if field_name in columns:
        return field_name

    for candidate in TEAM_FIELD_ALIASES.get(
        field_name,
        (),
    ):
        if candidate in columns:
            return candidate

    return None


def get_team_owner_column_name() -> str:
    columns = team_column_names()

    for candidate in (
        "user_id",
        "owner_id",
        "created_by_user_id",
    ):
        if candidate in columns:
            return candidate

    raise RuntimeError(
        "The Team model has no supported ownership column. "
        "Expected user_id, owner_id, or created_by_user_id."
    )


def editable_team_columns() -> dict[str, Column[Any]]:
    owner_column = get_team_owner_column_name()

    protected = {
        *PROTECTED_TEAM_COLUMNS,
        *READ_ONLY_TEAM_STATISTIC_COLUMNS,
        owner_column,
    }

    result: dict[str, Column[Any]] = {}

    for column in Team.__table__.columns:
        if column.primary_key:
            continue

        if column.name in protected:
            continue

        if column.name.endswith("_by_user_id"):
            continue

        result[column.name] = column

    return result


def required_team_create_columns() -> dict[str, Column[Any]]:
    result: dict[str, Column[Any]] = {}

    for name, column in editable_team_columns().items():
        has_default = (
            column.default is not None
            or column.server_default is not None
        )

        if not column.nullable and not has_default:
            result[name] = column

    return result


def team_player_columns() -> dict[str, Column[Any]]:
    return {
        column.name: column
        for column in TeamPlayer.__table__.columns
    }


def get_membership_team_column_name() -> str:
    columns = set(team_player_columns())

    for candidate in (
        "team_id",
        "squad_id",
    ):
        if candidate in columns:
            return candidate

    raise RuntimeError(
        "TeamPlayer has no supported team foreign-key column."
    )


def get_membership_player_column_name() -> str:
    columns = set(team_player_columns())

    for candidate in (
        "player_id",
        "member_id",
    ):
        if candidate in columns:
            return candidate

    raise RuntimeError(
        "TeamPlayer has no supported player foreign-key column."
    )


def resolve_membership_field(
    field_name: str,
) -> str | None:
    columns = set(team_player_columns())

    if field_name in columns:
        return field_name

    for candidate in MEMBERSHIP_FIELD_ALIASES.get(
        field_name,
        (),
    ):
        if candidate in columns:
            return candidate

    return None


def editable_membership_columns() -> dict[str, Column[Any]]:
    team_column = get_membership_team_column_name()
    player_column = get_membership_player_column_name()

    protected = {
        "id",
        team_column,
        player_column,
        "user_id",
        "owner_id",
        "created_by_user_id",
        "updated_by_user_id",
        "deleted_by_user_id",
        "added_by_user_id",
        "removed_by_user_id",
        "created_at",
        "updated_at",
        "deleted_at",
    }

    result: dict[str, Column[Any]] = {}

    for column in TeamPlayer.__table__.columns:
        if column.primary_key:
            continue

        if column.name in protected:
            continue

        if column.name.endswith("_by_user_id"):
            continue

        result[column.name] = column

    return result


def required_membership_create_columns() -> dict[str, Column[Any]]:
    result: dict[str, Column[Any]] = {}

    for name, column in editable_membership_columns().items():
        has_default = (
            column.default is not None
            or column.server_default is not None
        )

        if not column.nullable and not has_default:
            result[name] = column

    return result


def membership_actor_values(
    user_id: int,
) -> dict[str, int]:
    columns = team_player_columns()
    result: dict[str, int] = {}

    for candidate in (
        "user_id",
        "created_by_user_id",
        "added_by_user_id",
    ):
        if candidate in columns:
            result[candidate] = user_id

    return result


__all__ = [
    "Player",
    "Team",
    "TeamPlayer",
    "editable_membership_columns",
    "editable_team_columns",
    "get_membership_player_column_name",
    "get_membership_team_column_name",
    "get_team_owner_column_name",
    "membership_actor_values",
    "required_membership_create_columns",
    "required_team_create_columns",
    "resolve_membership_field",
    "resolve_team_field",
    "team_columns",
    "team_player_columns",
]