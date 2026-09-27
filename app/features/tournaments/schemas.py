from __future__ import annotations

from typing import Any


TOURNAMENT_FIELDS = {
    "competition_type_id",
    "tournament_type_id",
    "name",
    "short_name",
    "description",
    "organizer_name",
    "logo_url",
    "website_url",
    "country",
    "is_active",
}


CREATE_REQUIRED_FIELDS = {
    "competition_type_id",
    "name",
    "short_name",
}


class TournamentValidationError(ValueError):
    def __init__(
        self,
        errors: dict[str, list[str]],
    ) -> None:
        self.errors = errors

        message = "Tournament validation failed."
        super().__init__(message)


def _validate_positive_integer(
    value: Any,
    field_name: str,
    errors: dict[str, list[str]],
) -> int | None:
    if isinstance(value, bool):
        errors.setdefault(field_name, []).append(
            "Must be a positive integer."
        )
        return None

    if not isinstance(value, int):
        errors.setdefault(field_name, []).append(
            "Must be a positive integer."
        )
        return None

    if value <= 0:
        errors.setdefault(field_name, []).append(
            "Must be a positive integer."
        )
        return None

    return value


def _validate_string(
    value: Any,
    field_name: str,
    max_length: int,
    errors: dict[str, list[str]],
    required: bool = False,
) -> str | None:
    if value is None:
        if required:
            errors.setdefault(field_name, []).append(
                "This field is required."
            )
        return None

    if not isinstance(value, str):
        errors.setdefault(field_name, []).append(
            "Must be a string."
        )
        return None

    value = value.strip()

    if required and not value:
        errors.setdefault(field_name, []).append(
            "This field is required."
        )
        return None

    if len(value) > max_length:
        errors.setdefault(field_name, []).append(
            f"Must not exceed {max_length} characters."
        )
        return None

    return value


def validate_tournament_payload(
    payload: Any,
    *,
    partial: bool = False,
) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise TournamentValidationError(
            {
                "payload": [
                    "JSON request body must be an object."
                ]
            }
        )

    errors: dict[str, list[str]] = {}

    unknown_fields = set(payload) - TOURNAMENT_FIELDS

    if unknown_fields:
        errors["unknown_fields"] = [
            f"Unsupported field: {field}"
            for field in sorted(unknown_fields)
        ]

    if not partial:
        for field in CREATE_REQUIRED_FIELDS:
            if field not in payload:
                errors.setdefault(field, []).append(
                    "This field is required."
                )

    cleaned: dict[str, Any] = {}

    # ---------------------------------------------------------------
    # competition_type_id
    # ---------------------------------------------------------------

    if "competition_type_id" in payload:
        value = _validate_positive_integer(
            payload["competition_type_id"],
            "competition_type_id",
            errors,
        )

        if value is not None:
            cleaned["competition_type_id"] = value

    # ---------------------------------------------------------------
    # tournament_type_id
    # ---------------------------------------------------------------

    if "tournament_type_id" in payload:
        value = payload["tournament_type_id"]

        if value is None:
            cleaned["tournament_type_id"] = None
        else:
            parsed = _validate_positive_integer(
                value,
                "tournament_type_id",
                errors,
            )

            if parsed is not None:
                cleaned["tournament_type_id"] = parsed

    # ---------------------------------------------------------------
    # name
    # ---------------------------------------------------------------

    if "name" in payload:
        value = _validate_string(
            payload["name"],
            "name",
            150,
            errors,
            required=True,
        )

        if value is not None:
            cleaned["name"] = value

    # ---------------------------------------------------------------
    # short_name
    # ---------------------------------------------------------------

    if "short_name" in payload:
        value = _validate_string(
            payload["short_name"],
            "short_name",
            50,
            errors,
            required=True,
        )

        if value is not None:
            cleaned["short_name"] = value

    # ---------------------------------------------------------------
    # optional strings
    # ---------------------------------------------------------------

    string_fields = {
        "description": 10000,
        "organizer_name": 150,
        "logo_url": 500,
        "website_url": 500,
        "country": 100,
    }

    for field_name, max_length in string_fields.items():
        if field_name not in payload:
            continue

        value = payload[field_name]

        if value is None:
            cleaned[field_name] = None
            continue

        parsed = _validate_string(
            value,
            field_name,
            max_length,
            errors,
        )

        if parsed is not None:
            cleaned[field_name] = parsed

    # ---------------------------------------------------------------
    # is_active
    # ---------------------------------------------------------------

    if "is_active" in payload:
        value = payload["is_active"]

        if not isinstance(value, bool):
            errors.setdefault("is_active", []).append(
                "Must be a boolean."
            )
        else:
            cleaned["is_active"] = value

    if not partial and "is_active" not in cleaned:
        # Model default is True.
        cleaned["is_active"] = True

    if errors:
        raise TournamentValidationError(errors)

    if partial and not cleaned:
        raise TournamentValidationError(
            {
                "payload": [
                    "At least one editable field is required."
                ]
            }
        )

    return cleaned