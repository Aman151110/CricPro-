from __future__ import annotations

from typing import Any

from sqlalchemy import func, or_, select

import app.models  # noqa: F401
from app.common import NotFoundError
from app.extensions import db
from app.features.reference.constants import REFERENCE_RESOURCES
from app.features.reference.serializers import (
    serialize_reference_record,
)


def get_registered_models() -> dict[str, type]:
    """
    Return all registered SQLAlchemy models by class name.
    """

    return {
        mapper.class_.__name__: mapper.class_
        for mapper in db.Model.registry.mappers
    }


def get_resource_configuration(
    resource_name: str,
) -> dict[str, Any]:
    configuration = REFERENCE_RESOURCES.get(
        resource_name
    )

    if configuration is None:
        raise NotFoundError(
            message=(
                f"Reference resource '{resource_name}' "
                "does not exist."
            )
        )

    return configuration


def get_reference_model(
    resource_name: str,
) -> type:
    configuration = get_resource_configuration(
        resource_name
    )

    model_name = configuration["model_name"]
    model_class = get_registered_models().get(
        model_name
    )

    if model_class is None:
        raise NotFoundError(
            message=(
                f"Reference resource '{resource_name}' "
                "is not available in this installation."
            )
        )

    return model_class


def get_reference_catalog() -> list[dict[str, Any]]:
    """
    Return every supported reference API resource.
    """

    registered_models = get_registered_models()
    catalog: list[dict[str, Any]] = []

    for resource_name, configuration in (
        REFERENCE_RESOURCES.items()
    ):
        model_name = configuration["model_name"]

        catalog.append(
            {
                "resource": resource_name,
                "model": model_name,
                "label": configuration["label"],
                "description": configuration["description"],
                "available": (
                    model_name in registered_models
                ),
                "endpoint": (
                    f"/api/v1/reference/{resource_name}"
                ),
            }
        )

    return catalog


def _get_search_columns(
    model_class: type,
) -> list[Any]:
    searchable_column_names = (
        "code",
        "name",
        "short_name",
        "description",
    )

    return [
        getattr(model_class, column_name)
        for column_name in searchable_column_names
        if hasattr(model_class, column_name)
    ]


def _get_sort_columns(
    model_class: type,
) -> list[Any]:
    sort_column_names = (
        "display_order",
        "name",
        "code",
        "id",
    )

    return [
        getattr(model_class, column_name)
        for column_name in sort_column_names
        if hasattr(model_class, column_name)
    ]


def list_reference_records(
    resource_name: str,
    *,
    include_inactive: bool = False,
    search_text: str | None = None,
) -> list[dict[str, Any]]:
    model_class = get_reference_model(
        resource_name
    )

    statement = select(model_class)

    if (
        not include_inactive
        and hasattr(model_class, "is_active")
    ):
        statement = statement.where(
            model_class.is_active.is_(True)
        )

    if search_text:
        search_columns = _get_search_columns(
            model_class
        )

        if search_columns:
            pattern = f"%{search_text.lower()}%"

            statement = statement.where(
                or_(
                    *[
                        func.lower(column).like(pattern)
                        for column in search_columns
                    ]
                )
            )

    sort_columns = _get_sort_columns(
        model_class
    )

    if sort_columns:
        statement = statement.order_by(
            *sort_columns
        )

    records = (
        db.session.execute(statement)
        .scalars()
        .all()
    )

    return [
        serialize_reference_record(record)
        for record in records
    ]


def get_reference_record_by_id(
    resource_name: str,
    item_id: int,
) -> dict[str, Any]:
    model_class = get_reference_model(
        resource_name
    )

    record = db.session.get(
        model_class,
        item_id,
    )

    if record is None:
        raise NotFoundError(
            resource=(
                get_resource_configuration(
                    resource_name
                )["label"]
            ),
            identifier=item_id,
        )

    return serialize_reference_record(record)


def get_reference_record_by_code(
    resource_name: str,
    code: str,
) -> dict[str, Any]:
    model_class = get_reference_model(
        resource_name
    )

    if not hasattr(model_class, "code"):
        raise NotFoundError(
            message=(
                f"Reference resource '{resource_name}' "
                "does not support code lookup."
            )
        )

    normalized_code = code.strip().upper()

    statement = select(model_class).where(
        func.upper(model_class.code)
        == normalized_code
    )

    record = (
        db.session.execute(statement)
        .scalars()
        .one_or_none()
    )

    if record is None:
        raise NotFoundError(
            message=(
                f"No value with code '{code}' was found "
                f"in '{resource_name}'."
            )
        )

    return serialize_reference_record(record)