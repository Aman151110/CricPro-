from __future__ import annotations

from flask import (
    Blueprint,
    request,
)
from flask_login import (
    current_user,
    login_required,
)

from app.common import (
    created_response,
    deleted_response,
    get_pagination_params,
    require_json_object,
    success_response,
    updated_response,
)
from app.features.auth import csrf_protected
from app.features.players.schemas import (
    validate_create_player_payload,
    validate_player_list_query,
    validate_update_player_payload,
)
from app.features.players.serializers import (
    serialize_player,
)
from app.features.players.service import (
    create_player,
    delete_player,
    get_owned_player,
    list_owned_players,
    update_player,
)


players_bp = Blueprint(
    "players_api",
    __name__,
    url_prefix="/api/v1/players",
)


@players_bp.get("")
@players_bp.get("/")
@login_required
def list_players():
    pagination_params = (
        get_pagination_params()
    )

    query_data = validate_player_list_query(
        request.args
    )

    players, meta = list_owned_players(
        user_id=int(current_user.id),
        page=pagination_params.page,
        per_page=pagination_params.per_page,
        search_text=query_data["search"],
        filters=query_data["filters"],
        sort_by=query_data["sort_by"],
        sort_order=query_data["sort_order"],
        include_inactive=query_data[
            "include_inactive"
        ],
    )

    return success_response(
        message="Players retrieved successfully.",
        data=players,
        meta=meta,
    )


@players_bp.post("")
@players_bp.post("/")
@login_required
@csrf_protected
def create_player_route():
    payload = require_json_object(
        request.get_json(
            silent=True
        )
    )

    validated_data = (
        validate_create_player_payload(
            payload
        )
    )

    player = create_player(
        user_id=int(current_user.id),
        payload=validated_data,
    )

    return created_response(
        message="Player created successfully.",
        data={
            "player": serialize_player(
                player
            )
        },
    )


@players_bp.get("/<int:player_id>")
@login_required
def get_player_route(
    player_id: int,
):
    player = get_owned_player(
        user_id=int(current_user.id),
        player_id=player_id,
    )

    return success_response(
        message="Player retrieved successfully.",
        data={
            "player": serialize_player(
                player
            )
        },
    )


@players_bp.patch("/<int:player_id>")
@login_required
@csrf_protected
def update_player_route(
    player_id: int,
):
    payload = require_json_object(
        request.get_json(
            silent=True
        )
    )

    validated_data = (
        validate_update_player_payload(
            payload
        )
    )

    player = get_owned_player(
        user_id=int(current_user.id),
        player_id=player_id,
    )

    updated_player = update_player(
        player=player,
        payload=validated_data,
    )

    return updated_response(
        message="Player updated successfully.",
        data={
            "player": serialize_player(
                updated_player
            )
        },
    )


@players_bp.delete("/<int:player_id>")
@login_required
@csrf_protected
def delete_player_route(
    player_id: int,
):
    player = get_owned_player(
        user_id=int(current_user.id),
        player_id=player_id,
    )

    deletion_result = delete_player(
        player=player
    )

    return deleted_response(
        message="Player deleted successfully.",
        data=deletion_result,
    )