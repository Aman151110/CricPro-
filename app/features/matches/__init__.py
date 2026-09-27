from __future__ import annotations

from flask import Blueprint


matches_bp = Blueprint(
    "matches",
    __name__,
    url_prefix="/api/v1/matches",
)


from . import routes  # noqa: E402,F401


__all__ = [
    "matches_bp",
]