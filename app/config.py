from __future__ import annotations

import os
from datetime import timedelta

from dotenv import load_dotenv


load_dotenv()


BASE_DIR = os.path.abspath(
    os.path.dirname(__file__)
)


def _environment_boolean(
    variable_name: str,
    default: bool,
) -> bool:
    raw_value = os.getenv(
        variable_name
    )

    if raw_value is None:
        return default

    return raw_value.strip().lower() in {
        "true",
        "1",
        "yes",
        "on",
    }


class Config:
    # ------------------------------------------------------------------
    # Core Flask configuration
    # ------------------------------------------------------------------

    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "cricpro-development-secret-key",
    )

    JSON_SORT_KEYS = False

    MAX_CONTENT_LENGTH = (
        5 * 1024 * 1024
    )

    # ------------------------------------------------------------------
    # Database configuration
    # ------------------------------------------------------------------

    SQLALCHEMY_DATABASE_URI = (
        "sqlite:///"
        + os.path.join(
            BASE_DIR,
            "../database/cricpro.db",
        )
    )

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ------------------------------------------------------------------
    # Session cookie configuration
    # ------------------------------------------------------------------

    SESSION_COOKIE_NAME = "cricpro_session"

    SESSION_COOKIE_HTTPONLY = True

    SESSION_COOKIE_SECURE = (
        _environment_boolean(
            "SESSION_COOKIE_SECURE",
            False,
        )
    )

    SESSION_COOKIE_SAMESITE = os.getenv(
        "SESSION_COOKIE_SAMESITE",
        "Lax",
    )

    PERMANENT_SESSION_LIFETIME = timedelta(
        days=int(
            os.getenv(
                "SESSION_LIFETIME_DAYS",
                "7",
            )
        )
    )

    SESSION_REFRESH_EACH_REQUEST = True

    # ------------------------------------------------------------------
    # Flask-Login remember cookie
    # ------------------------------------------------------------------

    REMEMBER_COOKIE_NAME = "cricpro_remember"

    REMEMBER_COOKIE_HTTPONLY = True

    REMEMBER_COOKIE_SECURE = (
        _environment_boolean(
            "REMEMBER_COOKIE_SECURE",
            False,
        )
    )

    REMEMBER_COOKIE_SAMESITE = os.getenv(
        "REMEMBER_COOKIE_SAMESITE",
        "Lax",
    )

    REMEMBER_COOKIE_DURATION = timedelta(
        days=int(
            os.getenv(
                "REMEMBER_COOKIE_DAYS",
                "30",
            )
        )
    )

    REMEMBER_COOKIE_REFRESH_EACH_REQUEST = False

    # ------------------------------------------------------------------
    # Authentication CSRF configuration
    # ------------------------------------------------------------------

    AUTH_CSRF_HEADER_NAME = "X-CSRF-Token"

    AUTH_CSRF_SESSION_KEY = (
        "_auth_csrf_token"
    )