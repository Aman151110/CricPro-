from __future__ import annotations

from typing import Any, Mapping

from flask import Response, jsonify


def api_response(
    *,
    success: bool,
    message: str,
    data: Any = None,
    errors: Any = None,
    meta: Mapping[str, Any] | None = None,
    code: str | None = None,
    status_code: int = 200,
    headers: Mapping[str, str] | None = None,
) -> tuple[Response, int]:
    """
    Create the standard CricPro API response.

    Response format:

        {
            "success": true,
            "message": "Player created successfully.",
            "data": {},
            "errors": null,
            "meta": {}
        }
    """

    payload: dict[str, Any] = {
        "success": success,
        "message": message,
        "data": data,
        "errors": errors,
    }

    if meta is not None:
        payload["meta"] = dict(meta)

    if code is not None:
        payload["code"] = code

    response = jsonify(payload)

    if headers:
        for header_name, header_value in headers.items():
            response.headers[header_name] = header_value

    return response, status_code


def success_response(
    *,
    message: str = "Request completed successfully.",
    data: Any = None,
    meta: Mapping[str, Any] | None = None,
    status_code: int = 200,
    headers: Mapping[str, str] | None = None,
) -> tuple[Response, int]:
    return api_response(
        success=True,
        message=message,
        data=data,
        errors=None,
        meta=meta,
        status_code=status_code,
        headers=headers,
    )


def created_response(
    *,
    message: str = "Resource created successfully.",
    data: Any = None,
    headers: Mapping[str, str] | None = None,
) -> tuple[Response, int]:
    return success_response(
        message=message,
        data=data,
        status_code=201,
        headers=headers,
    )


def updated_response(
    *,
    message: str = "Resource updated successfully.",
    data: Any = None,
) -> tuple[Response, int]:
    return success_response(
        message=message,
        data=data,
        status_code=200,
    )


def deleted_response(
    *,
    message: str = "Resource deleted successfully.",
    data: Any = None,
) -> tuple[Response, int]:
    return success_response(
        message=message,
        data=data,
        status_code=200,
    )


def error_response(
    *,
    message: str,
    errors: Any = None,
    code: str | None = None,
    status_code: int = 400,
    meta: Mapping[str, Any] | None = None,
) -> tuple[Response, int]:
    return api_response(
        success=False,
        message=message,
        data=None,
        errors=errors,
        meta=meta,
        code=code,
        status_code=status_code,
    )