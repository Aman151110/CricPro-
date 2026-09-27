from __future__ import annotations

from typing import Any

from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.core import CricketMatch

from .model_utils import (
    editable_match_columns,
    get_match_column,
    sortable_match_columns,
)
from .schemas import (
    MatchValidationError,
    validate_match_payload,
)


class MatchNotFoundError(ValueError):
    """
    Raised when an owned Match cannot be found.
    """


class MatchConflictError(ValueError):
    """
    Raised when Match data conflicts with an existing constraint.
    """


def _validate_foreign_keys(
    payload: dict[str, Any],
    owner_id: int,
) -> None:
    """
    Validate foreign-key references.

    For user-owned referenced resources such as teams/grounds,
    also make sure the referenced resource belongs to the
    authenticated user.
    """

    errors: dict[str, list[str]] = {}

    for name, value in payload.items():
        if value is None:
            continue

        column = get_match_column(name)

        if column is None:
            continue

        for foreign_key in column.foreign_keys:
            target_column = foreign_key.column
            target_table = target_column.table

            row = db.session.execute(
                db.select(target_table).where(
                    target_column == value
                )
            ).first()

            if row is None:
                errors.setdefault(name, []).append(
                    "Referenced record does not exist."
                )
                continue

            # ----------------------------------------------------
            # If the referenced table is user-owned, enforce
            # ownership isolation.
            # ----------------------------------------------------

            if "user_id" in target_table.c:
                target_owner_column = target_table.c.user_id

                target_owner = db.session.execute(
                    db.select(target_owner_column).where(
                        target_column == value
                    )
                ).scalar_one_or_none()

                if (
                    target_owner is not None
                    and target_owner != owner_id
                ):
                    errors.setdefault(name, []).append(
                        "Referenced record does not belong "
                        "to the authenticated user."
                    )

    if errors:
        raise MatchValidationError(errors)


def _validate_match_team_pair(
    payload: dict[str, Any],
) -> None:
    """
    A Match cannot have the same team as both Team One and Team Two.
    """

    team_one_id = payload.get("team_one_id")
    team_two_id = payload.get("team_two_id")

    if (
        team_one_id is not None
        and team_two_id is not None
        and team_one_id == team_two_id
    ):
        raise MatchValidationError(
            {
                "team_two_id": [
                    "Team one and team two must be different."
                ]
            }
        )


def _get_owned_match(
    owner_id: int,
    match_id: int,
    *,
    include_inactive: bool = False,
) -> CricketMatch:
    query = (
        db.select(CricketMatch)
        .where(
            CricketMatch.id == match_id,
            CricketMatch.user_id == owner_id,
        )
    )

    if not include_inactive:
        query = query.where(
            CricketMatch.is_active.is_(True)
        )

    match = db.session.scalar(query)

    if match is None:
        raise MatchNotFoundError(
            f"Match {match_id} was not found."
        )

    return match


def create_match(
    owner_id: int,
    payload: dict[str, Any],
) -> CricketMatch:
    cleaned = validate_match_payload(
        payload,
        partial=False,
    )

    _validate_foreign_keys(
        cleaned,
        owner_id,
    )

    _validate_match_team_pair(cleaned)

    match = CricketMatch(
        user_id=owner_id,
        **cleaned,
    )

    try:
        db.session.add(match)
        db.session.commit()

    except IntegrityError as exc:
        db.session.rollback()

        raise MatchConflictError(
            "Match could not be created because the "
            "submitted data conflicts with an existing "
            "database constraint."
        ) from exc

    return match


def list_matches(
    owner_id: int,
    *,
    page: int = 1,
    per_page: int = 20,
    search: str | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    include_inactive: bool = False,
) -> tuple[list[CricketMatch], dict[str, Any]]:

    if page < 1:
        raise MatchValidationError(
            {
                "page": [
                    "Page must be at least 1."
                ]
            }
        )

    if per_page < 1 or per_page > 100:
        raise MatchValidationError(
            {
                "per_page": [
                    "per_page must be between 1 and 100."
                ]
            }
        )

    if sort_by not in sortable_match_columns():
        raise MatchValidationError(
            {
                "sort_by": [
                    "Invalid sort field."
                ]
            }
        )

    sort_order = sort_order.lower()

    if sort_order not in {"asc", "desc"}:
        raise MatchValidationError(
            {
                "sort_order": [
                    "sort_order must be 'asc' or 'desc'."
                ]
            }
        )

    query = db.select(CricketMatch).where(
        CricketMatch.user_id == owner_id
    )

    if not include_inactive:
        query = query.where(
            CricketMatch.is_active.is_(True)
        )

    if search:
        search_text = f"%{search.strip()}%"

        search_columns = []

        for name in (
            "title",
            "result_summary",
            "notes",
        ):
            column = get_match_column(name)

            if column is not None:
                search_columns.append(
                    column.ilike(search_text)
                )

        if search_columns:
            query = query.where(
                or_(*search_columns)
            )

    sort_column = get_match_column(sort_by)

    if sort_column is None:
        sort_column = CricketMatch.created_at

    if sort_order == "asc":
        query = query.order_by(
            sort_column.asc()
        )
    else:
        query = query.order_by(
            sort_column.desc()
        )

    total_items = db.session.scalar(
        db.select(
            db.func.count()
        ).select_from(
            query.subquery()
        )
    ) or 0

    offset = (page - 1) * per_page

    matches = list(
        db.session.scalars(
            query.offset(offset).limit(per_page)
        )
    )

    total_pages = (
        (total_items + per_page - 1) // per_page
        if total_items
        else 0
    )

    meta = {
        "page": page,
        "per_page": per_page,
        "total_items": total_items,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_previous": page > 1 and total_pages > 0,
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
    }

    return matches, meta


def get_match(
    owner_id: int,
    match_id: int,
    *,
    include_inactive: bool = False,
) -> CricketMatch:

    return _get_owned_match(
        owner_id,
        match_id,
        include_inactive=include_inactive,
    )


def update_match(
    owner_id: int,
    match_id: int,
    payload: dict[str, Any],
) -> CricketMatch:

    match = _get_owned_match(
        owner_id,
        match_id,
    )

    cleaned = validate_match_payload(
        payload,
        partial=True,
    )

    _validate_foreign_keys(
        cleaned,
        owner_id,
    )

    # Validate the resulting team combination.
    resulting_values = {
        "team_one_id": getattr(
            match,
            "team_one_id",
            None,
        ),
        "team_two_id": getattr(
            match,
            "team_two_id",
            None,
        ),
    }

    resulting_values.update(
        {
            key: value
            for key, value in cleaned.items()
            if key in resulting_values
        }
    )

    _validate_match_team_pair(
        resulting_values
    )

    for name, value in cleaned.items():
        setattr(
            match,
            name,
            value,
        )

    try:
        db.session.commit()

    except IntegrityError as exc:
        db.session.rollback()

        raise MatchConflictError(
            "Match could not be updated because the "
            "submitted data conflicts with an existing "
            "database constraint."
        ) from exc

    return match


def delete_match(
    owner_id: int,
    match_id: int,
) -> CricketMatch:

    match = _get_owned_match(
        owner_id,
        match_id,
    )

    match.is_active = False

    db.session.commit()

    return match