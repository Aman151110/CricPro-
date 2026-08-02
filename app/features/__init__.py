from __future__ import annotations

from flask import Flask

from .auth import auth_bp
from .players import players_bp
from .reference import reference_bp
from .teams import teams_bp


def register_feature_blueprints(
    app: Flask,
) -> None:
    """
    Register all CricPro feature blueprints.
    """

    app.register_blueprint(
        auth_bp
    )

    app.register_blueprint(
        reference_bp
    )

    app.register_blueprint(
        players_bp
    )

    app.register_blueprint(
        teams_bp
    )


__all__ = [
    "register_feature_blueprints",
]