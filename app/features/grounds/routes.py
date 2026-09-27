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
from app.features.grounds.schemas import (
    validate_create_ground_payload,
    validate_ground_list_query,
    validate_update_ground_payload,
)
from app.features.grounds.serializers import (
    serialize_ground,
)
from app.features.grounds.service import (
    create_ground,
    delete_ground,
    get_owned_ground,
    list_owned_grounds,
    update_ground,
)


grounds_bp = Blueprint(
    "grounds_api",
    __name__,
    url_prefix="/api/v1/grounds",
)


@grounds_bp.get("")
@grounds_bp.get("/")
@login_required
def list_grounds():
    pagination_params = (
        get_pagination_params()
    )

    query_data = validate_ground_list_query(
        request.args
    )

    grounds, meta = list_owned_grounds(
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
        message="Grounds retrieved successfully.",
        data=grounds,
        meta=meta,
    )


@grounds_bp.post("")
@grounds_bp.post("/")
@login_required
@csrf_protected
def create_ground_route():
    payload = require_json_object(
        request.get_json(
            silent=True
        )
    )

    validated_data = (
        validate_create_ground_payload(
            payload
        )
    )

    ground = create_ground(
        user_id=int(current_user.id),
        payload=validated_data,
    )

    return created_response(
        message="Ground created successfully.",
        data={
            "ground": serialize_ground(
                ground
            )
        },
    )


@grounds_bp.get("/<int:ground_id>")
@login_required
def get_ground_route(
    ground_id: int,
):
    ground = get_owned_ground(
        user_id=int(current_user.id),
        ground_id=ground_id,
    )

    return success_response(
        message="Ground retrieved successfully.",
        data={
            "ground": serialize_ground(
                ground
            )
        },
    )


@grounds_bp.patch("/<int:ground_id>")
@login_required
@csrf_protected
def update_ground_route(
    ground_id: int,
):
    payload = require_json_object(
        request.get_json(
            silent=True
        )
    )

    validated_data = (
        validate_update_ground_payload(
            payload
        )
    )

    ground = get_owned_ground(
        user_id=int(current_user.id),
        ground_id=ground_id,
    )

    ground = update_ground(
        user_id=int(current_user.id),
        ground=ground,
        payload=validated_data,
    )

    return updated_response(
        message="Ground updated successfully.",
        data={
            "ground": serialize_ground(
                ground
            )
        },
    )


@grounds_bp.delete("/<int:ground_id>")
@login_required
@csrf_protected
def delete_ground_route(
    ground_id: int,
):
    ground = get_owned_ground(
        user_id=int(current_user.id),
        ground_id=ground_id,
    )

    result = delete_ground(
        ground=ground
    )

    return deleted_response(
        message="Ground deleted successfully.",
        data=result,
    )