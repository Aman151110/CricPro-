from __future__ import annotations

from flask import request
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from app.common.responses import (
    created_response,
    deleted_response,
    error_response,
    success_response,
    updated_response,
)
from app.features.auth import csrf_protected

from . import matches_bp
from .serializers import (
    serialize_match,
    serialize_matches,
)
from .schemas import MatchValidationError
from .service import (
    MatchConflictError,
    MatchNotFoundError,
    create_match,
    delete_match,
    get_match,
    list_matches,
    update_match,
)


def _query_bool(
    name: str,
    default: bool = False,
) -> bool:
    value = request.args.get(name)

    if value is None:
        return default

    return value.strip().lower() in {
        "1",
        "true",
        "yes",
    }


def _query_int(
    name: str,
    default: int,
) -> int:
    value = request.args.get(name)

    if value is None:
        return default

    try:
        return int(value)
    except ValueError as exc:
        raise MatchValidationError(
            {
                name: [
                    f"{name} must be an integer."
                ]
            }
        ) from exc


@matches_bp.get("")
@login_required
def list_matches_route():
    """
    List matches belonging to the authenticated user.
    """

    try:
        page = _query_int(
            "page",
            1,
        )

        per_page = _query_int(
            "per_page",
            20,
        )

        matches, meta = list_matches(
            current_user.id,
            page=page,
            per_page=per_page,
            search=request.args.get("search"),
            sort_by=request.args.get(
                "sort_by",
                "created_at",
            ),
            sort_order=request.args.get(
                "sort_order",
                "desc",
            ),
            include_inactive=_query_bool(
                "include_inactive",
                False,
            ),
        )

        return success_response(
            message="Matches retrieved successfully.",
            data={
                "matches": serialize_matches(
                    matches
                )
            },
            meta=meta,
        )

    except MatchValidationError as exc:
        return error_response(
            message="Invalid match query.",
            errors=exc.errors,
            code="INVALID_QUERY",
            status_code=400,
        )


@matches_bp.post("")
@login_required
@csrf_protected
def create_match_route():
    """
    Create a new Match owned by the authenticated user.
    """

    payload = request.get_json(
        silent=True
    )

    try:
        match = create_match(
            current_user.id,
            payload,
        )

        return created_response(
            message="Match created successfully.",
            data={
                "match": serialize_match(
                    match
                )
            },
        )

    except MatchValidationError as exc:
        return error_response(
            message="Match validation failed.",
            errors=exc.errors,
            code="VALIDATION_ERROR",
            status_code=400,
        )

    except MatchConflictError as exc:
        return error_response(
            message=str(exc),
            code="CONFLICT",
            status_code=409,
        )


@matches_bp.get("/<int:match_id>")
@login_required
def get_match_route(
    match_id: int,
):
    """
    Retrieve one Match owned by the authenticated user.
    """

    try:
        match = get_match(
            current_user.id,
            match_id,
        )

        return success_response(
            message="Match retrieved successfully.",
            data={
                "match": serialize_match(
                    match
                )
            },
        )

    except MatchNotFoundError as exc:
        return error_response(
            message=str(exc),
            code="NOT_FOUND",
            status_code=404,
        )


@matches_bp.patch("/<int:match_id>")
@login_required
@csrf_protected
def update_match_route(
    match_id: int,
):
    """
    Update an existing Match.
    """

    payload = request.get_json(
        silent=True
    )

    try:
        match = update_match(
            current_user.id,
            match_id,
            payload,
        )

        return updated_response(
            message="Match updated successfully.",
            data={
                "match": serialize_match(
                    match
                )
            },
        )

    except MatchValidationError as exc:
        return error_response(
            message="Match validation failed.",
            errors=exc.errors,
            code="VALIDATION_ERROR",
            status_code=400,
        )

    except MatchNotFoundError as exc:
        return error_response(
            message=str(exc),
            code="NOT_FOUND",
            status_code=404,
        )

    except MatchConflictError as exc:
        return error_response(
            message=str(exc),
            code="CONFLICT",
            status_code=409,
        )


@matches_bp.delete("/<int:match_id>")
@login_required
@csrf_protected
def delete_match_route(
    match_id: int,
):
    """
    Soft-delete a Match by setting is_active=False.
    """

    try:
        match = delete_match(
            current_user.id,
            match_id,
        )

        return deleted_response(
            message="Match deleted successfully.",
            data={
                "match": serialize_match(
                    match
                )
            },
        )

    except MatchNotFoundError as exc:
        return error_response(
            message=str(exc),
            code="NOT_FOUND",
            status_code=404,
        )