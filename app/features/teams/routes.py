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
from app.features.auth import (
    csrf_protected,
)
from app.features.teams.schemas import (
    parse_boolean,
    validate_add_team_player_payload,
    validate_create_team_payload,
    validate_team_list_query,
    validate_update_team_payload,
    validate_update_team_player_payload,
)
from app.features.teams.serializers import (
    serialize_team,
    serialize_team_player,
)
from app.features.teams.service import (
    add_player_to_team,
    create_team,
    delete_team,
    get_owned_team,
    list_owned_teams,
    list_team_players,
    remove_player_from_team,
    update_team,
    update_team_player,
)


teams_bp = Blueprint(
    "teams_api",
    __name__,
    url_prefix="/api/v1/teams",
)


@teams_bp.get("")
@teams_bp.get("/")
@login_required
def list_teams():
    pagination_params = (
        get_pagination_params()
    )

    query_data = validate_team_list_query(
        request.args
    )

    teams, meta = list_owned_teams(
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
        message="Teams retrieved successfully.",
        data=teams,
        meta=meta,
    )


@teams_bp.post("")
@teams_bp.post("/")
@login_required
@csrf_protected
def create_team_route():
    payload = require_json_object(
        request.get_json(
            silent=True
        )
    )

    validated_data = validate_create_team_payload(
        payload
    )

    team = create_team(
        user_id=int(current_user.id),
        payload=validated_data,
    )

    return created_response(
        message="Team created successfully.",
        data={
            "team": serialize_team(team)
        },
    )


@teams_bp.get("/<int:team_id>")
@login_required
def get_team_route(
    team_id: int,
):
    team = get_owned_team(
        user_id=int(current_user.id),
        team_id=team_id,
    )

    return success_response(
        message="Team retrieved successfully.",
        data={
            "team": serialize_team(team)
        },
    )


@teams_bp.patch("/<int:team_id>")
@login_required
@csrf_protected
def update_team_route(
    team_id: int,
):
    payload = require_json_object(
        request.get_json(
            silent=True
        )
    )

    validated_data = validate_update_team_payload(
        payload
    )

    team = get_owned_team(
        user_id=int(current_user.id),
        team_id=team_id,
    )

    team = update_team(
        user_id=int(current_user.id),
        team=team,
        payload=validated_data,
    )

    return updated_response(
        message="Team updated successfully.",
        data={
            "team": serialize_team(team)
        },
    )


@teams_bp.delete("/<int:team_id>")
@login_required
@csrf_protected
def delete_team_route(
    team_id: int,
):
    team = get_owned_team(
        user_id=int(current_user.id),
        team_id=team_id,
    )

    result = delete_team(
        team=team
    )

    return deleted_response(
        message="Team deleted successfully.",
        data=result,
    )


@teams_bp.get(
    "/<int:team_id>/players"
)
@login_required
def list_team_players_route(
    team_id: int,
):
    team = get_owned_team(
        user_id=int(current_user.id),
        team_id=team_id,
    )

    include_inactive = parse_boolean(
        request.args.get(
            "include_inactive",
            "false",
        ),
        field_name="include_inactive",
    )

    players = list_team_players(
        team=team,
        include_inactive=include_inactive,
    )

    return success_response(
        message="Team players retrieved successfully.",
        data=players,
        meta={
            "team_id": team.id,
            "total_players": len(players),
            "include_inactive": include_inactive,
        },
    )


@teams_bp.post(
    "/<int:team_id>/players"
)
@login_required
@csrf_protected
def add_team_player_route(
    team_id: int,
):
    payload = require_json_object(
        request.get_json(
            silent=True
        )
    )

    validated_data = (
        validate_add_team_player_payload(
            payload
        )
    )

    team = get_owned_team(
        user_id=int(current_user.id),
        team_id=team_id,
    )

    membership = add_player_to_team(
        user_id=int(current_user.id),
        team=team,
        player_id=validated_data[
            "player_id"
        ],
        membership_payload=validated_data[
            "membership"
        ],
    )

    return created_response(
        message="Player added to team successfully.",
        data={
            "team_player": serialize_team_player(
                membership
            )
        },
    )


@teams_bp.patch(
    "/<int:team_id>/players/<int:player_id>"
)
@login_required
@csrf_protected
def update_team_player_route(
    team_id: int,
    player_id: int,
):
    payload = require_json_object(
        request.get_json(
            silent=True
        )
    )

    validated_data = (
        validate_update_team_player_payload(
            payload
        )
    )

    team = get_owned_team(
        user_id=int(current_user.id),
        team_id=team_id,
    )

    membership = update_team_player(
        user_id=int(current_user.id),
        team=team,
        player_id=player_id,
        payload=validated_data,
    )

    return updated_response(
        message="Team player updated successfully.",
        data={
            "team_player": serialize_team_player(
                membership
            )
        },
    )


@teams_bp.delete(
    "/<int:team_id>/players/<int:player_id>"
)
@login_required
@csrf_protected
def remove_team_player_route(
    team_id: int,
    player_id: int,
):
    team = get_owned_team(
        user_id=int(current_user.id),
        team_id=team_id,
    )

    result = remove_player_from_team(
        user_id=int(current_user.id),
        team=team,
        player_id=player_id,
    )

    return deleted_response(
        message="Player removed from team successfully.",
        data=result,
    )