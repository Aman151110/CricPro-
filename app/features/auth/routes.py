from __future__ import annotations

from flask import (
    Blueprint,
    current_app,
    request,
    session,
)
from flask_login import (
    current_user,
    login_required,
    login_user,
    logout_user,
)

from app.common import (
    created_response,
    require_json_object,
    success_response,
)
from app.features.auth.schemas import (
    validate_change_password_payload,
    validate_login_payload,
    validate_register_payload,
)
from app.features.auth.security import (
    csrf_protected,
    get_csrf_token,
    rotate_csrf_token,
)
from app.features.auth.serializers import (
    serialize_authenticated_user,
)
from app.features.auth.service import (
    authenticate_user,
    change_user_password,
    register_user,
)


auth_bp = Blueprint(
    "auth_api",
    __name__,
    url_prefix="/api/v1/auth",
)


NO_STORE_HEADERS = {
    "Cache-Control": (
        "no-store, no-cache, must-revalidate, "
        "max-age=0"
    ),
    "Pragma": "no-cache",
}


@auth_bp.get("/csrf")
def get_auth_csrf_token():
    token = get_csrf_token()

    return success_response(
        message="Security token retrieved successfully.",
        data={
            "csrf_token": token,
            "header_name": current_app.config.get(
                "AUTH_CSRF_HEADER_NAME",
                "X-CSRF-Token",
            ),
        },
        headers=NO_STORE_HEADERS,
    )


@auth_bp.post("/register")
@csrf_protected
def register():
    payload = require_json_object(
        request.get_json(silent=True)
    )

    validated_data = (
        validate_register_payload(payload)
    )

    user = register_user(
        validated_data
    )

    # Remove the previous anonymous session identifier before login.
    session.clear()

    csrf_token = rotate_csrf_token()

    login_user(
        user,
        remember=False,
        fresh=True,
    )

    session.permanent = False

    return created_response(
        message="Account registered successfully.",
        data={
            "user": serialize_authenticated_user(
                user
            ),
            "csrf_token": csrf_token,
        },
        headers=NO_STORE_HEADERS,
    )


@auth_bp.post("/login")
@csrf_protected
def login():
    payload = require_json_object(
        request.get_json(silent=True)
    )

    validated_data = validate_login_payload(
        payload
    )

    user = authenticate_user(
        identifier=validated_data["identifier"],
        password=validated_data["password"],
    )

    # Protect against session fixation.
    session.clear()

    csrf_token = rotate_csrf_token()

    login_user(
        user,
        remember=validated_data["remember"],
        duration=current_app.config.get(
            "REMEMBER_COOKIE_DURATION"
        ),
        fresh=True,
    )

    session.permanent = validated_data[
        "remember"
    ]

    return success_response(
        message="Login successful.",
        data={
            "user": serialize_authenticated_user(
                user
            ),
            "csrf_token": csrf_token,
        },
        headers=NO_STORE_HEADERS,
    )


@auth_bp.get("/me")
@login_required
def get_current_user():
    return success_response(
        message=(
            "Authenticated user retrieved "
            "successfully."
        ),
        data={
            "user": serialize_authenticated_user(
                current_user
            )
        },
        headers=NO_STORE_HEADERS,
    )


@auth_bp.post("/change-password")
@login_required
@csrf_protected
def change_password():
    payload = require_json_object(
        request.get_json(silent=True)
    )

    validated_data = (
        validate_change_password_payload(
            payload
        )
    )

    user = change_user_password(
        user=current_user,
        current_password=validated_data[
            "current_password"
        ],
        new_password=validated_data[
            "new_password"
        ],
    )

    csrf_token = rotate_csrf_token()

    return success_response(
        message="Password changed successfully.",
        data={
            "user": serialize_authenticated_user(
                user
            ),
            "csrf_token": csrf_token,
        },
        headers=NO_STORE_HEADERS,
    )


@auth_bp.post("/logout")
@login_required
@csrf_protected
def logout():
    logout_user()

    session.clear()

    csrf_token = rotate_csrf_token()

    return success_response(
        message="Logout successful.",
        data={
            "csrf_token": csrf_token,
        },
        headers=NO_STORE_HEADERS,
    )