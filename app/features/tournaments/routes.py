from __future__ import annotations

from math import ceil

from flask import Blueprint, jsonify, request
from flask_login import current_user, login_required

from app.common import (
    created_response,
    deleted_response,
    success_response,
    updated_response,
)
from app.features.auth.security import csrf_protected

from .model_utils import TOURNAMENT_SORTABLE_COLUMNS
from .schemas import (
    TournamentValidationError,
    validate_tournament_payload,
)
from .serializers import (
    serialize_tournament,
    serialize_tournaments,
)
from .service import (
    TournamentConflictError,
    TournamentNotFoundError,
    TournamentReferenceError,
    create_tournament,
    deactivate_tournament,
    get_tournament_for_owner,
    list_tournaments,
    update_tournament,
)


tournaments_bp = Blueprint(
    "tournaments",
    __name__,
    url_prefix="/api/v1/tournaments",
)


def _error_response(
    *,
    code: str,
    message: str,
    errors: dict,
    status_code: int,
):
    return (
        jsonify(
            {
                "success": False,
                "code": code,
                "message": message,
                "data": None,
                "errors": errors,
            }
        ),
        status_code,
    )


def _parse_bool(
    value: str | None,
    default: bool = False,
) -> bool:
    if value is None:
        return default

    normalized = value.strip().lower()

    if normalized in {
        "true",
        "1",
        "yes",
        "on",
    }:
        return True

    if normalized in {
        "false",
        "0",
        "no",
        "off",
    }:
        return False

    raise ValueError(
        "Boolean query parameter must be true or false."
    )


@tournaments_bp.get("")
@login_required
def list_tournament_route():
    try:
        page = int(
            request.args.get(
                "page",
                1,
            )
        )

        per_page = int(
            request.args.get(
                "per_page",
                20,
            )
        )

    except ValueError:
        return _error_response(
            code="INVALID_QUERY",
            message="Invalid pagination parameters.",
            errors={
                "pagination": [
                    "page and per_page must be integers."
                ]
            },
            status_code=400,
        )

    if page < 1:
        return _error_response(
            code="INVALID_QUERY",
            message="Invalid page.",
            errors={
                "page": [
                    "Page must be at least 1."
                ]
            },
            status_code=400,
        )

    if per_page < 1 or per_page > 100:
        return _error_response(
            code="INVALID_QUERY",
            message="Invalid per_page.",
            errors={
                "per_page": [
                    "per_page must be between 1 and 100."
                ]
            },
            status_code=400,
        )

    search = request.args.get(
        "search",
        default=None,
        type=str,
    )

    sort_by = request.args.get(
        "sort_by",
        default="created_at",
        type=str,
    )

    sort_order = request.args.get(
        "sort_order",
        default="desc",
        type=str,
    ).lower()

    if sort_by not in TOURNAMENT_SORTABLE_COLUMNS:
        return _error_response(
            code="INVALID_QUERY",
            message="Invalid sort field.",
            errors={
                "sort_by": [
                    f"Supported values: "
                    f"{', '.join(sorted(TOURNAMENT_SORTABLE_COLUMNS))}"
                ]
            },
            status_code=400,
        )

    if sort_order not in {
        "asc",
        "desc",
    }:
        return _error_response(
            code="INVALID_QUERY",
            message="Invalid sort order.",
            errors={
                "sort_order": [
                    "sort_order must be asc or desc."
                ]
            },
            status_code=400,
        )

    try:
        include_inactive = _parse_bool(
            request.args.get("include_inactive"),
            default=False,
        )

    except ValueError as exc:
        return _error_response(
            code="INVALID_QUERY",
            message="Invalid include_inactive value.",
            errors={
                "include_inactive": [
                    str(exc)
                ]
            },
            status_code=400,
        )

    tournaments, total_items = list_tournaments(
        current_user.id,
        page=page,
        per_page=per_page,
        search=search,
        sort_by=sort_by,
        sort_order=sort_order,
        include_inactive=include_inactive,
    )

    total_pages = (
        ceil(total_items / per_page)
        if total_items
        else 0
    )

    return success_response(
        message="Tournaments retrieved successfully.",
        data={
            "tournaments": serialize_tournaments(
                tournaments
            )
        },
        meta={
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total_items": total_items,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_previous": page > 1,
                "next_page": (
                    page + 1
                    if page < total_pages
                    else None
                ),
                "previous_page": (
                    page - 1
                    if page > 1
                    else None
                ),
            },
            "filters": {
                "search": search,
                "sort_by": sort_by,
                "sort_order": sort_order,
                "include_inactive": include_inactive,
            },
        },
    )


@tournaments_bp.post("")
@login_required
@csrf_protected
def create_tournament_route():
    payload = request.get_json(
        silent=True
    )

    try:
        data = validate_tournament_payload(
            payload,
            partial=False,
        )

    except TournamentValidationError as exc:
        return _error_response(
            code="VALIDATION_ERROR",
            message="Tournament validation failed.",
            errors=exc.errors,
            status_code=400,
        )

    try:
        tournament = create_tournament(
            current_user.id,
            data,
        )

    except TournamentReferenceError as exc:
        return _error_response(
            code="INVALID_REFERENCE",
            message="One or more referenced records do not exist.",
            errors=exc.errors,
            status_code=400,
        )

    except TournamentConflictError as exc:
        return _error_response(
            code="CONFLICT",
            message="Tournament already exists.",
            errors=exc.errors,
            status_code=409,
        )

    return created_response(
        message="Tournament created successfully.",
        data={
            "tournament": serialize_tournament(
                tournament
            )
        },
    )


@tournaments_bp.get("/<int:tournament_id>")
@login_required
def get_tournament_route(
    tournament_id: int,
):
    try:
        tournament = get_tournament_for_owner(
            current_user.id,
            tournament_id,
        )

    except TournamentNotFoundError:
        return _error_response(
            code="NOT_FOUND",
            message="Tournament not found.",
            errors={
                "tournament": [
                    "Tournament does not exist."
                ]
            },
            status_code=404,
        )

    return success_response(
        message="Tournament retrieved successfully.",
        data={
            "tournament": serialize_tournament(
                tournament
            )
        },
    )


@tournaments_bp.patch("/<int:tournament_id>")
@login_required
@csrf_protected
def update_tournament_route(
    tournament_id: int,
):
    payload = request.get_json(
        silent=True
    )

    try:
        data = validate_tournament_payload(
            payload,
            partial=True,
        )

    except TournamentValidationError as exc:
        return _error_response(
            code="VALIDATION_ERROR",
            message="Tournament validation failed.",
            errors=exc.errors,
            status_code=400,
        )

    try:
        tournament = update_tournament(
            current_user.id,
            tournament_id,
            data,
        )

    except TournamentNotFoundError:
        return _error_response(
            code="NOT_FOUND",
            message="Tournament not found.",
            errors={
                "tournament": [
                    "Tournament does not exist."
                ]
            },
            status_code=404,
        )

    except TournamentReferenceError as exc:
        return _error_response(
            code="INVALID_REFERENCE",
            message="One or more referenced records do not exist.",
            errors=exc.errors,
            status_code=400,
        )

    except TournamentConflictError as exc:
        return _error_response(
            code="CONFLICT",
            message="Tournament update conflicts with another tournament.",
            errors=exc.errors,
            status_code=409,
        )

    return updated_response(
        message="Tournament updated successfully.",
        data={
            "tournament": serialize_tournament(
                tournament
            )
        },
    )


@tournaments_bp.delete("/<int:tournament_id>")
@login_required
@csrf_protected
def delete_tournament_route(
    tournament_id: int,
):
    try:
        tournament = deactivate_tournament(
            current_user.id,
            tournament_id,
        )

    except TournamentNotFoundError:
        return _error_response(
            code="NOT_FOUND",
            message="Tournament not found.",
            errors={
                "tournament": [
                    "Tournament does not exist."
                ]
            },
            status_code=404,
        )

    return deleted_response(
        message="Tournament deactivated successfully.",
        data={
            "tournament": serialize_tournament(
                tournament
            )
        },
    )