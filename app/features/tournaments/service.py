from __future__ import annotations

from typing import Any

from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import (
    CompetitionType,
    Tournament,
    TournamentType,
)

from .model_utils import get_tournament_sort_column


class TournamentNotFoundError(Exception):
    pass


class TournamentConflictError(Exception):
    def __init__(
        self,
        errors: dict[str, list[str]],
    ) -> None:
        self.errors = errors
        super().__init__("Tournament already exists.")


class TournamentReferenceError(Exception):
    def __init__(
        self,
        errors: dict[str, list[str]],
    ) -> None:
        self.errors = errors
        super().__init__("Invalid tournament reference.")


def _validate_references(
    data: dict[str, Any],
) -> None:
    errors: dict[str, list[str]] = {}

    competition_type_id = data.get(
        "competition_type_id"
    )

    if competition_type_id is not None:
        competition_type = db.session.get(
            CompetitionType,
            competition_type_id,
        )

        if competition_type is None:
            errors.setdefault(
                "competition_type_id",
                [],
            ).append(
                "Competition type does not exist."
            )

    if "tournament_type_id" in data:
        tournament_type_id = data.get(
            "tournament_type_id"
        )

        if tournament_type_id is not None:
            tournament_type = db.session.get(
                TournamentType,
                tournament_type_id,
            )

            if tournament_type is None:
                errors.setdefault(
                    "tournament_type_id",
                    [],
                ).append(
                    "Tournament type does not exist."
                )

    if errors:
        raise TournamentReferenceError(errors)


def _check_duplicate(
    user_id: int,
    data: dict[str, Any],
    *,
    exclude_id: int | None = None,
) -> None:
    errors: dict[str, list[str]] = {}

    name = data.get("name")

    if name is not None:
        stmt = select(Tournament.id).where(
            Tournament.user_id == user_id,
            func.lower(Tournament.name)
            == func.lower(name),
        )

        if exclude_id is not None:
            stmt = stmt.where(
                Tournament.id != exclude_id
            )

        existing_id = db.session.scalar(stmt)

        if existing_id is not None:
            errors.setdefault(
                "name",
                [],
            ).append(
                "A tournament with this name already exists."
            )

    short_name = data.get("short_name")

    if short_name is not None:
        stmt = select(Tournament.id).where(
            Tournament.user_id == user_id,
            func.lower(Tournament.short_name)
            == func.lower(short_name),
        )

        if exclude_id is not None:
            stmt = stmt.where(
                Tournament.id != exclude_id
            )

        existing_id = db.session.scalar(stmt)

        if existing_id is not None:
            errors.setdefault(
                "short_name",
                [],
            ).append(
                "A tournament with this short name already exists."
            )

    if errors:
        raise TournamentConflictError(errors)


def get_tournament_for_owner(
    user_id: int,
    tournament_id: int,
) -> Tournament:
    stmt = select(Tournament).where(
        Tournament.id == tournament_id,
        Tournament.user_id == user_id,
    )

    tournament = db.session.scalar(stmt)

    if tournament is None:
        raise TournamentNotFoundError()

    return tournament


def list_tournaments(
    user_id: int,
    *,
    page: int = 1,
    per_page: int = 20,
    search: str | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    include_inactive: bool = False,
) -> tuple[list[Tournament], int]:
    sort_column = get_tournament_sort_column(
        sort_by
    )

    filters = [
        Tournament.user_id == user_id,
    ]

    if not include_inactive:
        filters.append(
            Tournament.is_active.is_(True)
        )

    if search:
        search_pattern = f"%{search.strip()}%"

        filters.append(
            or_(
                Tournament.name.ilike(search_pattern),
                Tournament.short_name.ilike(
                    search_pattern
                ),
                Tournament.organizer_name.ilike(
                    search_pattern
                ),
                Tournament.country.ilike(
                    search_pattern
                ),
            )
        )

    count_stmt = select(
        func.count(Tournament.id)
    ).where(*filters)

    total_items = db.session.scalar(
        count_stmt
    ) or 0

    if sort_order.lower() == "asc":
        ordering = sort_column.asc()
    else:
        ordering = sort_column.desc()

    stmt = (
        select(Tournament)
        .where(*filters)
        .order_by(ordering)
        .offset((page - 1) * per_page)
        .limit(per_page)
    )

    tournaments = list(
        db.session.scalars(stmt).all()
    )

    return tournaments, total_items


def create_tournament(
    user_id: int,
    data: dict[str, Any],
) -> Tournament:
    _validate_references(data)

    _check_duplicate(
        user_id,
        data,
    )

    tournament = Tournament(
        user_id=user_id,
        **data,
    )

    db.session.add(tournament)

    try:
        db.session.commit()

    except IntegrityError:
        db.session.rollback()

        raise TournamentConflictError(
            {
                "tournament": [
                    "A tournament with the same "
                    "name or short name already exists."
                ]
            }
        )

    return tournament


def update_tournament(
    user_id: int,
    tournament_id: int,
    data: dict[str, Any],
) -> Tournament:
    tournament = get_tournament_for_owner(
        user_id,
        tournament_id,
    )

    _validate_references(data)

    _check_duplicate(
        user_id,
        data,
        exclude_id=tournament.id,
    )

    for field_name, value in data.items():
        setattr(
            tournament,
            field_name,
            value,
        )

    try:
        db.session.commit()

    except IntegrityError:
        db.session.rollback()

        raise TournamentConflictError(
            {
                "tournament": [
                    "Tournament update violates "
                    "a uniqueness constraint."
                ]
            }
        )

    return tournament


def deactivate_tournament(
    user_id: int,
    tournament_id: int,
) -> Tournament:
    tournament = get_tournament_for_owner(
        user_id,
        tournament_id,
    )

    tournament.is_active = False

    db.session.commit()

    return tournament