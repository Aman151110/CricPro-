from __future__ import annotations

from flask import Blueprint, request

from app.common import (
    ValidationError,
    success_response,
)
from app.features.reference.constants import (
    REFERENCE_CACHE_SECONDS,
)
from app.features.reference.service import (
    get_reference_catalog,
    get_reference_record_by_code,
    get_reference_record_by_id,
    list_reference_records,
)


reference_bp = Blueprint(
    "reference_api",
    __name__,
    url_prefix="/api/v1/reference",
)


def _cache_headers() -> dict[str, str]:
    return {
        "Cache-Control": (
            f"public, max-age={REFERENCE_CACHE_SECONDS}"
        )
    }


def _parse_include_inactive() -> bool:
    raw_value = request.args.get(
        "include_inactive",
        "false",
    )

    normalized = raw_value.strip().lower()

    if normalized in {
        "true",
        "1",
        "yes",
        "on",
    }:
        return True

    if normalized in {
        "false",
        "0",
        "no",
        "off",
        "",
    }:
        return False

    raise ValidationError(
        errors={
            "include_inactive": [
                (
                    "include_inactive must be "
                    "true or false."
                )
            ]
        }
    )


def _parse_search_text() -> str | None:
    search_text = request.args.get(
        "search"
    )

    if search_text is None:
        return None

    search_text = search_text.strip()

    if not search_text:
        return None

    if len(search_text) > 100:
        raise ValidationError(
            errors={
                "search": [
                    (
                        "search cannot contain more "
                        "than 100 characters."
                    )
                ]
            }
        )

    return search_text


@reference_bp.get("")
@reference_bp.get("/")
def list_reference_resources():
    resources = get_reference_catalog()

    return success_response(
        message="Reference resources retrieved successfully.",
        data=resources,
        meta={
            "total_resources": len(resources),
            "available_resources": sum(
                1
                for resource in resources
                if resource["available"]
            ),
        },
        headers=_cache_headers(),
    )


@reference_bp.get("/<string:resource_name>")
def list_reference_values(
    resource_name: str,
):
    include_inactive = (
        _parse_include_inactive()
    )

    search_text = _parse_search_text()

    values = list_reference_records(
        resource_name,
        include_inactive=include_inactive,
        search_text=search_text,
    )

    return success_response(
        message=(
            f"Reference values for "
            f"'{resource_name}' retrieved successfully."
        ),
        data=values,
        meta={
            "resource": resource_name,
            "total_items": len(values),
            "include_inactive": include_inactive,
            "search": search_text,
        },
        headers=_cache_headers(),
    )


@reference_bp.get(
    "/<string:resource_name>/code/<string:code>"
)
def get_reference_value_by_code(
    resource_name: str,
    code: str,
):
    value = get_reference_record_by_code(
        resource_name,
        code,
    )

    return success_response(
        message="Reference value retrieved successfully.",
        data=value,
        headers=_cache_headers(),
    )


@reference_bp.get(
    "/<string:resource_name>/<int:item_id>"
)
def get_reference_value_by_id(
    resource_name: str,
    item_id: int,
):
    value = get_reference_record_by_id(
        resource_name,
        item_id,
    )

    return success_response(
        message="Reference value retrieved successfully.",
        data=value,
        headers=_cache_headers(),
    )