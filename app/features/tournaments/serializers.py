from __future__ import annotations

from typing import Any

from app.models import Tournament


def _serialize_datetime(value: Any) -> str | None:
    if value is None:
        return None

    return value.isoformat()


def serialize_tournament(
    tournament: Tournament,
) -> dict[str, Any]:
    return {
        "id": tournament.id,
        "user_id": tournament.user_id,

        "competition_type_id": (
            tournament.competition_type_id
        ),

        "tournament_type_id": (
            tournament.tournament_type_id
        ),

        "name": tournament.name,
        "short_name": tournament.short_name,
        "description": tournament.description,
        "organizer_name": tournament.organizer_name,
        "logo_url": tournament.logo_url,
        "website_url": tournament.website_url,
        "country": tournament.country,
        "is_active": tournament.is_active,

        "created_at": _serialize_datetime(
            tournament.created_at
        ),

        "updated_at": _serialize_datetime(
            tournament.updated_at
        ),
    }


def serialize_tournaments(
    tournaments: list[Tournament],
) -> list[dict[str, Any]]:
    return [
        serialize_tournament(tournament)
        for tournament in tournaments
    ]