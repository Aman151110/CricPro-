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
from app.features.players.model_utils import (
    editable_player_columns,
    get_player_owner_column_name,
    player_columns,
)
from app.features.players.serializers import (
    serialize_player,
)
from app.models.core.player import Player


def _player_owner_attribute() -> Any:
    return getattr(
        Player,
        get_player_owner_column_name(),
    )


def _target_model_for_column(
    column: Any,
) -> type | None:
    """
    Find the mapped model targeted by a foreign-key column.
    """

    foreign_keys = list(
        column.foreign_keys
    )

    if not foreign_keys:
        return None

    target_table = foreign_keys[0].column.table

    for mapper in db.Model.registry.mappers:
        if mapper.local_table is target_table:
            return mapper.class_

    return None


def _validate_foreign_keys(
    payload: dict[str, Any],
) -> None:
    columns = player_columns()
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

        target_model = _target_model_for_column(
            column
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
            hasattr(
                target_record,
                "is_active",
            )
            and not target_record.is_active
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

    if errors:
        raise ValidationError(
            message="One or more player references are invalid.",
            errors=errors,
        )


def get_owned_player(
    *,
    user_id: int,
    player_id: int,
) -> Player:
    owner_attribute = (
        _player_owner_attribute()
    )

    statement = select(Player).where(
        Player.id == player_id,
        owner_attribute == user_id,
    )

    player = (
        db.session.execute(statement)
        .scalars()
        .one_or_none()
    )

    if player is None:
        raise NotFoundError(
            resource="Player",
            identifier=player_id,
        )

    return player


def list_owned_players(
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
    owner_attribute = (
        _player_owner_attribute()
    )

    statement = select(Player).where(
        owner_attribute == user_id
    )

    columns = player_columns()

    if (
        not include_inactive
        and "is_active" in columns
    ):
        statement = statement.where(
            Player.is_active.is_(True)
        )

    for field_name, value in filters.items():
        if field_name not in columns:
            continue

        statement = statement.where(
            getattr(
                Player,
                field_name,
            )
            == value
        )

    if search_text:
        searchable_columns = []

        for field_name in (
            "full_name",
            "name",
            "display_name",
            "short_name",
            "phone",
            "phone_number",
            "city",
            "state",
            "country",
        ):
            column = columns.get(
                field_name
            )

            if column is None:
                continue

            if isinstance(
                column.type,
                (
                    String,
                    Text,
                ),
            ):
                searchable_columns.append(
                    getattr(
                        Player,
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
            Player,
            sort_by,
        )
    else:
        default_sort_name = next(
            (
                field_name
                for field_name in (
                    "created_at",
                    "full_name",
                    "name",
                    "id",
                )
                if field_name in columns
            ),
            "id",
        )

        sort_column = getattr(
            Player,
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
        serializer=serialize_player,
    )


def create_player(
    *,
    user_id: int,
    payload: dict[str, Any],
) -> Player:
    _validate_foreign_keys(
        payload
    )

    owner_column = (
        get_player_owner_column_name()
    )

    player_data = {
        **payload,
        owner_column: user_id,
    }

    player = Player(
        **player_data
    )

    db.session.add(player)
    db.session.commit()
    db.session.refresh(player)

    return player


def update_player(
    *,
    player: Player,
    payload: dict[str, Any],
) -> Player:
    _validate_foreign_keys(
        payload
    )

    editable = editable_player_columns()

    for field_name, value in payload.items():
        if field_name not in editable:
            continue

        setattr(
            player,
            field_name,
            value,
        )

    db.session.commit()
    db.session.refresh(player)

    return player


def delete_player(
    *,
    player: Player,
) -> dict[str, Any]:
    """
    Archive the player when is_active is available.

    Otherwise, permanently remove the record.
    """

    columns = player_columns()

    if "is_active" in columns:
        if player.is_active is False:
            raise ConflictError(
                message="The player has already been deleted.",
                errors={
                    "player": [
                        "This player is already inactive."
                    ]
                },
                code="PLAYER_ALREADY_DELETED",
            )

        player.is_active = False
        db.session.commit()

        return {
            "id": player.id,
            "deletion_type": "archived",
        }

    player_id = player.id

    db.session.delete(player)
    db.session.commit()

    return {
        "id": player_id,
        "deletion_type": "permanent",
    }