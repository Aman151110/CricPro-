from __future__ import annotations

from typing import Any

from sqlalchemy import (
    String,
    Text,
    func,
    or_,
    select,
)

from app.common import (
    ConflictError,
    NotFoundError,
    ValidationError,
    paginate,
    serialize_pagination,
)
from app.extensions import db
from app.features.players.service import (
    get_owned_player,
)
from app.features.teams.model_utils import (
    Player,
    Team,
    TeamPlayer,
    editable_membership_columns,
    editable_team_columns,
    get_membership_player_column_name,
    get_membership_team_column_name,
    get_team_owner_column_name,
    membership_actor_values,
    team_columns,
    team_player_columns,
)
from app.features.teams.serializers import (
    serialize_team,
    serialize_team_player,
)


def ownership_column_for_model(
    model_class: type,
) -> str | None:
    columns = {
        column.name
        for column in model_class.__table__.columns
    }

    for candidate in (
        "user_id",
        "owner_id",
        "created_by_user_id",
    ):
        if candidate in columns:
            return candidate

    return None


def mapped_model_for_table(
    table: Any,
) -> type | None:
    for mapper in db.Model.registry.mappers:
        if mapper.local_table is table:
            return mapper.class_

    return None


def validate_model_foreign_keys(
    *,
    model_class: type,
    payload: dict[str, Any],
    user_id: int,
) -> None:
    columns = {
        column.name: column
        for column in model_class.__table__.columns
    }

    errors: dict[str, list[str]] = {}

    for field_name, value in payload.items():
        if value is None:
            continue

        column = columns.get(
            field_name
        )

        if (
            column is None
            or not column.foreign_keys
        ):
            continue

        foreign_key = next(
            iter(column.foreign_keys)
        )

        target_model = mapped_model_for_table(
            foreign_key.column.table
        )

        if target_model is None:
            continue

        target_record = db.session.get(
            target_model,
            value,
        )

        if target_record is None:
            errors.setdefault(
                field_name,
                [],
            ).append(
                (
                    f"No valid {target_model.__name__} "
                    f"record exists with id {value}."
                )
            )
            continue

        if (
            hasattr(target_record, "is_active")
            and target_record.is_active is False
        ):
            errors.setdefault(
                field_name,
                [],
            ).append(
                (
                    f"The selected {target_model.__name__} "
                    "record is inactive."
                )
            )

        target_owner_column = (
            ownership_column_for_model(
                target_model
            )
        )

        if (
            target_owner_column is not None
            and getattr(
                target_record,
                target_owner_column,
            )
            != user_id
        ):
            errors.setdefault(
                field_name,
                [],
            ).append(
                (
                    f"The selected {target_model.__name__} "
                    "does not belong to the authenticated user."
                )
            )

    if errors:
        raise ValidationError(
            message="One or more related records are invalid.",
            errors=errors,
        )


def team_owner_attribute() -> Any:
    return getattr(
        Team,
        get_team_owner_column_name(),
    )


def get_owned_team(
    *,
    user_id: int,
    team_id: int,
) -> Team:
    statement = select(Team).where(
        Team.id == team_id,
        team_owner_attribute() == user_id,
    )

    team = (
        db.session.execute(statement)
        .scalars()
        .one_or_none()
    )

    if team is None:
        raise NotFoundError(
            resource="Team",
            identifier=team_id,
        )

    return team


def list_owned_teams(
    *,
    user_id: int,
    page: int,
    per_page: int,
    search_text: str | None,
    filters: dict[str, Any],
    sort_by: str | None,
    sort_order: str,
    include_inactive: bool,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    statement = select(Team).where(
        team_owner_attribute() == user_id
    )

    columns = team_columns()

    if (
        not include_inactive
        and "is_active" in columns
    ):
        statement = statement.where(
            Team.is_active.is_(True)
        )

    for field_name, value in filters.items():
        if field_name in columns:
            statement = statement.where(
                getattr(
                    Team,
                    field_name,
                )
                == value
            )

    if search_text:
        searchable_columns = []

        for field_name in (
            "name",
            "team_name",
            "full_name",
            "short_name",
            "abbreviation",
            "code",
            "team_code",
            "city",
            "state",
            "country",
        ):
            column = columns.get(
                field_name
            )

            if (
                column is not None
                and isinstance(
                    column.type,
                    (
                        String,
                        Text,
                    ),
                )
            ):
                searchable_columns.append(
                    getattr(
                        Team,
                        field_name,
                    )
                )

        if searchable_columns:
            pattern = (
                f"%{search_text.lower()}%"
            )

            statement = statement.where(
                or_(
                    *[
                        func.lower(column).like(
                            pattern
                        )
                        for column in searchable_columns
                    ]
                )
            )

    if (
        sort_by is not None
        and sort_by in columns
    ):
        sort_column = getattr(
            Team,
            sort_by,
        )
    else:
        default_sort_name = next(
            (
                field_name
                for field_name in (
                    "created_at",
                    "name",
                    "team_name",
                    "id",
                )
                if field_name in columns
            ),
            "id",
        )

        sort_column = getattr(
            Team,
            default_sort_name,
        )

    if sort_order == "desc":
        statement = statement.order_by(
            sort_column.desc()
        )
    else:
        statement = statement.order_by(
            sort_column.asc()
        )

    pagination = paginate(
        statement,
        page=page,
        per_page=per_page,
        error_out=False,
    )

    return serialize_pagination(
        pagination,
        serializer=serialize_team,
    )


def create_team(
    *,
    user_id: int,
    payload: dict[str, Any],
) -> Team:
    validate_model_foreign_keys(
        model_class=Team,
        payload=payload,
        user_id=user_id,
    )

    team_data = {
        **payload,
        get_team_owner_column_name(): user_id,
    }

    team = Team(
        **team_data
    )

    db.session.add(team)
    db.session.commit()
    db.session.refresh(team)

    return team


def update_team(
    *,
    user_id: int,
    team: Team,
    payload: dict[str, Any],
) -> Team:
    validate_model_foreign_keys(
        model_class=Team,
        payload=payload,
        user_id=user_id,
    )

    editable = editable_team_columns()

    for field_name, value in payload.items():
        if field_name in editable:
            setattr(
                team,
                field_name,
                value,
            )

    db.session.commit()
    db.session.refresh(team)

    return team


def delete_team(
    *,
    team: Team,
) -> dict[str, Any]:
    columns = team_columns()

    if "is_active" in columns:
        if team.is_active is False:
            raise ConflictError(
                message="The team has already been deleted.",
                errors={
                    "team": [
                        "This team is already inactive."
                    ]
                },
                code="TEAM_ALREADY_DELETED",
            )

        team.is_active = False
        db.session.commit()

        return {
            "id": team.id,
            "deletion_type": "archived",
        }

    team_id = team.id

    db.session.delete(team)
    db.session.commit()

    return {
        "id": team_id,
        "deletion_type": "permanent",
    }


def get_team_membership(
    *,
    team_id: int,
    player_id: int,
) -> TeamPlayer | None:
    team_column = getattr(
        TeamPlayer,
        get_membership_team_column_name(),
    )

    player_column = getattr(
        TeamPlayer,
        get_membership_player_column_name(),
    )

    statement = select(TeamPlayer).where(
        team_column == team_id,
        player_column == player_id,
    )

    return (
        db.session.execute(statement)
        .scalars()
        .one_or_none()
    )


def list_team_players(
    *,
    team: Team,
    include_inactive: bool,
) -> list[dict[str, Any]]:
    team_column = getattr(
        TeamPlayer,
        get_membership_team_column_name(),
    )

    statement = select(TeamPlayer).where(
        team_column == team.id
    )

    columns = team_player_columns()

    if (
        not include_inactive
        and "is_active" in columns
    ):
        statement = statement.where(
            TeamPlayer.is_active.is_(True)
        )

    if "created_at" in columns:
        statement = statement.order_by(
            TeamPlayer.created_at.asc()
        )
    elif "id" in columns:
        statement = statement.order_by(
            TeamPlayer.id.asc()
        )

    memberships = (
        db.session.execute(statement)
        .scalars()
        .all()
    )

    result: list[dict[str, Any]] = []

    player_column_name = (
        get_membership_player_column_name()
    )

    for membership in memberships:
        player_id = getattr(
            membership,
            player_column_name,
        )

        player = db.session.get(
            Player,
            player_id,
        )

        result.append(
            serialize_team_player(
                membership,
                player=player,
            )
        )

    return result


def add_player_to_team(
    *,
    user_id: int,
    team: Team,
    player_id: int,
    membership_payload: dict[str, Any],
) -> TeamPlayer:
    player = get_owned_player(
        user_id=user_id,
        player_id=player_id,
    )

    validate_model_foreign_keys(
        model_class=TeamPlayer,
        payload=membership_payload,
        user_id=user_id,
    )

    existing = get_team_membership(
        team_id=team.id,
        player_id=player.id,
    )

    membership_columns = (
        team_player_columns()
    )

    if existing is not None:
        if (
            "is_active" in membership_columns
            and existing.is_active is False
        ):
            existing.is_active = True

            for field_name, value in (
                membership_payload.items()
            ):
                if field_name in editable_membership_columns():
                    setattr(
                        existing,
                        field_name,
                        value,
                    )

            db.session.commit()
            db.session.refresh(existing)

            return existing

        raise ConflictError(
            message="The player is already in this team.",
            errors={
                "player_id": [
                    "This player already has a team membership."
                ]
            },
            code="PLAYER_ALREADY_IN_TEAM",
        )

    membership_data = {
        get_membership_team_column_name(): team.id,
        get_membership_player_column_name(): player.id,
        **membership_actor_values(user_id),
        **membership_payload,
    }

    membership = TeamPlayer(
        **membership_data
    )

    db.session.add(membership)
    db.session.commit()
    db.session.refresh(membership)

    return membership


def update_team_player(
    *,
    user_id: int,
    team: Team,
    player_id: int,
    payload: dict[str, Any],
) -> TeamPlayer:
    get_owned_player(
        user_id=user_id,
        player_id=player_id,
    )

    membership = get_team_membership(
        team_id=team.id,
        player_id=player_id,
    )

    if membership is None:
        raise NotFoundError(
            message=(
                f"Player {player_id} is not a member "
                f"of team {team.id}."
            )
        )

    validate_model_foreign_keys(
        model_class=TeamPlayer,
        payload=payload,
        user_id=user_id,
    )

    editable = editable_membership_columns()

    for field_name, value in payload.items():
        if field_name in editable:
            setattr(
                membership,
                field_name,
                value,
            )

    columns = team_player_columns()

    if "updated_by_user_id" in columns:
        membership.updated_by_user_id = user_id

    db.session.commit()
    db.session.refresh(membership)

    return membership


def remove_player_from_team(
    *,
    user_id: int,
    team: Team,
    player_id: int,
) -> dict[str, Any]:
    get_owned_player(
        user_id=user_id,
        player_id=player_id,
    )

    membership = get_team_membership(
        team_id=team.id,
        player_id=player_id,
    )

    if membership is None:
        raise NotFoundError(
            message=(
                f"Player {player_id} is not a member "
                f"of team {team.id}."
            )
        )

    columns = team_player_columns()

    if "is_active" in columns:
        if membership.is_active is False:
            raise ConflictError(
                message="The membership is already inactive.",
                code="TEAM_MEMBERSHIP_ALREADY_INACTIVE",
            )

        membership.is_active = False

        if "removed_by_user_id" in columns:
            membership.removed_by_user_id = user_id

        db.session.commit()

        return {
            "team_id": team.id,
            "player_id": player_id,
            "deletion_type": "archived",
        }

    db.session.delete(membership)
    db.session.commit()

    return {
        "team_id": team.id,
        "player_id": player_id,
        "deletion_type": "permanent",
    }