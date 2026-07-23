from flask import Flask

from app.config import Config

from app.extensions import (
    db,
    migrate,
    bcrypt,
    login_manager
)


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


    return app