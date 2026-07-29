from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

from flask import request

from app.common.exceptions import ValidationError
from app.extensions import db


DEFAULT_PAGE = 1
DEFAULT_PER_PAGE = 20
MAX_PER_PAGE = 100


@dataclass(frozen=True)
class PaginationParams:
    page: int
    per_page: int


def _parse_positive_integer(
    raw_value: Any,
    *,
    field_name: str,
    default: int,
    minimum: int = 1,
    maximum: int | None = None,
) -> int:
    if raw_value in (None, ""):
        return default

    try:
        value = int(raw_value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must be a valid integer."
                ]
            }
        ) from exc

    if value < minimum:
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} must be at least {minimum}."
                ]
            }
        )

    if maximum is not None and value > maximum:
        raise ValidationError(
            errors={
                field_name: [
                    f"{field_name} cannot be greater than {maximum}."
                ]
            }
        )

    return value


def get_pagination_params(
    *,
    default_page: int = DEFAULT_PAGE,
    default_per_page: int = DEFAULT_PER_PAGE,
    max_per_page: int = MAX_PER_PAGE,
) -> PaginationParams:
    """
    Read and validate page/per_page query parameters.

    Example:
        /api/players?page=2&per_page=25
    """

    page = _parse_positive_integer(
        request.args.get("page"),
        field_name="page",
        default=default_page,
        minimum=1,
    )

    per_page = _parse_positive_integer(
        request.args.get("per_page"),
        field_name="per_page",
        default=default_per_page,
        minimum=1,
        maximum=max_per_page,
    )

    return PaginationParams(
        page=page,
        per_page=per_page,
    )


def paginate(
    query_or_statement: Any,
    *,
    page: int | None = None,
    per_page: int | None = None,
    max_per_page: int = MAX_PER_PAGE,
    error_out: bool = False,
) -> Any:
    """
    Paginate either:

    1. A SQLAlchemy select statement.
    2. A legacy Flask-SQLAlchemy query object.
    """

    if page is None or per_page is None:
        params = get_pagination_params(
            max_per_page=max_per_page,
        )

        page = params.page
        per_page = params.per_page

    if hasattr(query_or_statement, "paginate"):
        return query_or_statement.paginate(
            page=page,
            per_page=per_page,
            error_out=error_out,
            max_per_page=max_per_page,
        )

    return db.paginate(
        query_or_statement,
        page=page,
        per_page=per_page,
        error_out=error_out,
        max_per_page=max_per_page,
    )


def pagination_meta(pagination: Any) -> dict[str, Any]:
    """
    Convert Flask-SQLAlchemy pagination data into API metadata.
    """

    return {
        "pagination": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total_items": pagination.total,
            "total_pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_previous": pagination.has_prev,
            "next_page": pagination.next_num,
            "previous_page": pagination.prev_num,
        }
    }


def serialize_pagination(
    pagination: Any,
    *,
    serializer: Callable[[Any], Any] | None = None,
) -> tuple[list[Any], dict[str, Any]]:
    """
    Serialize pagination items and return metadata.

    Example:

        players, meta = serialize_pagination(
            pagination,
            serializer=lambda player: player.to_dict(),
        )
    """

    if serializer is None:
        items = list(pagination.items)
    else:
        items = [
            serializer(item)
            for item in pagination.items
        ]

    return items, pagination_meta(pagination)