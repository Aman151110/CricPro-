from __future__ import annotations

from flask import Flask

from .reference import reference_bp


def register_feature_blueprints(
    app: Flask,
) -> None:
    """
    Register all application feature blueprints.
    """

    app.register_blueprint(
        reference_bp
    )


__all__ = [
    "register_feature_blueprints",
]