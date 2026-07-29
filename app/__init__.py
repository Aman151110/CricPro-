from flask import Flask

from app.config import Config

from app.extensions import (
    db,
    migrate,
    bcrypt,
    login_manager
)

from app.common import register_error_handlers


def create_app():

    app = Flask(__name__)


    app.config.from_object(
        Config
    )


    db.init_app(app)

    migrate.init_app(
        app,
        db
    )


    bcrypt.init_app(
        app
    )


    login_manager.init_app(
        app
    )


    from app.routes import main

    # Import all database models
    from app import models
    app.register_blueprint(
        main
    )

    # Global JSON error handlers
    register_error_handlers(app)

    return app