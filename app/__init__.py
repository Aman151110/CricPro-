from __future__ import annotations

from flask import Flask

from app.common import register_error_handlers
from app.config import Config
from app.extensions import db, migrate
from app.features import register_feature_blueprints


def create_app(
    config_object: object = Config,
) -> Flask:
    """
    Create and configure the CricPro Flask application.

    Application initialization order:
        1. Create Flask application.
        2. Load configuration.
        3. Initialize Flask extensions.
        4. Register feature blueprints.
        5. Register global error handlers.
    """

    app = Flask(__name__)

    # ---------------------------------------------------------------
    # Application configuration
    # ---------------------------------------------------------------

    app.config.from_object(config_object)

    # ---------------------------------------------------------------
    # Flask extensions
    # ---------------------------------------------------------------

    db.init_app(app)
    migrate.init_app(app, db)

    # ---------------------------------------------------------------
    # Feature blueprints
    # ---------------------------------------------------------------

    register_feature_blueprints(app)

    # ---------------------------------------------------------------
    # Global JSON error handlers
    # ---------------------------------------------------------------

    register_error_handlers(app)

    return app