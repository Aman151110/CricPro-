from __future__ import annotations

from typing import Any

from sqlalchemy import (
    String,
    Text,
    func,
    or_,
    select,
)

from app.common import (
    ConflictError,
    NotFoundError,
    ValidationError,
    paginate,
    serialize_pagination,
)
from app.extensions import db
from app.features.grounds.model_utils import (
    Ground,
    editable_ground_columns,
    get_ground_owner_column_name,
    ground_columns,
)
from app.features.grounds.serializers import (
    serialize_ground,
)


def ownership_column_for_model(
    model_class: type,
) -> str | None:
    columns = {
        column.name
        for column in model_class.__table__.columns
    }

    for candidate in (
        "user_id",
        "owner_id",
        "created_by_user_id",
    ):
        if candidate in columns:
            return candidate

    return None


def mapped_model_for_table(
    table: Any,
) -> type | None:
    for mapper in db.Model.registry.mappers:
        if mapper.local_table is table:
            return mapper.class_

    return None


def validate_ground_foreign_keys(
    *,
    payload: dict[str, Any],
    user_id: int,
) -> None:
    columns = ground_columns()
    errors: dict[str, list[str]] = {}

    for field_name, value in payload.items():
        if value is None:
            continue

        column = columns.get(
            field_name
        )

        if (
            column is None
            or not column.foreign_keys
        ):
            continue

        foreign_key = next(
            iter(column.foreign_keys)
        )

        target_model = mapped_model_for_table(
            foreign_key.column.table
        )

        if target_model is None:
            continue

        target_record = db.session.get(
            target_model,
            value,
        )

        if target_record is None:
            errors.setdefault(
                field_name,
                [],
            ).append(
                (
                    f"No valid {target_model.__name__} "
                    f"record exists with id {value}."
                )
            )
            continue

        if (
            hasattr(target_record, "is_active")
            and target_record.is_active is False
        ):
            errors.setdefault(
                field_name,
                [],
            ).append(
                (
                    f"The selected {target_model.__name__} "
                    "record is inactive."
                )
            )

        target_owner_column = ownership_column_for_model(
            target_model
        )

        if target_owner_column is not None:
            target_owner_id = getattr(
                target_record,
                target_owner_column,
                None,
            )

            if (
                target_owner_id is not None
                and target_owner_id != user_id
            ):
                errors.setdefault(
                    field_name,
                    [],
                ).append(
                    (
                        f"The selected {target_model.__name__} "
                        "does not belong to the authenticated user."
                    )
                )

    if errors:
        raise ValidationError(
            message="One or more Ground references are invalid.",
            errors=errors,
        )


def ground_owner_attribute() -> Any:
    return getattr(
        Ground,
        get_ground_owner_column_name(),
    )


def get_owned_ground(
    *,
    user_id: int,
    ground_id: int,
) -> Ground:
    statement = select(Ground).where(
        Ground.id == ground_id,
        ground_owner_attribute() == user_id,
    )

    ground = (
        db.session.execute(statement)
        .scalars()
        .one_or_none()
    )

    if ground is None:
        raise NotFoundError(
            resource="Ground",
            identifier=ground_id,
        )

    return ground


def list_owned_grounds(
    *,
    user_id: int,
    page: int,
    per_page: int,
    search_text: str | None,
    filters: dict[str, Any],
    sort_by: str | None,
    sort_order: str,
    include_inactive: bool,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    statement = select(Ground).where(
        ground_owner_attribute() == user_id
    )

    columns = ground_columns()

    if (
        not include_inactive
        and "is_active" in columns
    ):
        statement = statement.where(
            Ground.is_active.is_(True)
        )

    for field_name, value in filters.items():
        if field_name in columns:
            statement = statement.where(
                getattr(
                    Ground,
                    field_name,
                )
                == value
            )

    if search_text:
        searchable_columns = []

        for field_name in (
            "name",
            "ground_name",
            "full_name",
            "short_name",
            "display_name",
            "code",
            "ground_code",
            "address",
            "city",
            "state",
            "country",
        ):
            column = columns.get(
                field_name
            )

            if (
                column is not None
                and isinstance(
                    column.type,
                    (
                        String,
                        Text,
                    ),
                )
            ):
                searchable_columns.append(
                    getattr(
                        Ground,
                        field_name,
                    )
                )

        if searchable_columns:
            pattern = (
                f"%{search_text.lower()}%"
            )

            statement = statement.where(
                or_(
                    *[
                        func.lower(column).like(
                            pattern
                        )
                        for column in searchable_columns
                    ]
                )
            )

    if (
        sort_by is not None
        and sort_by in columns
    ):
        sort_column = getattr(
            Ground,
            sort_by,
        )
    else:
        default_sort_name = next(
            (
                field_name
                for field_name in (
                    "created_at",
                    "name",
                    "ground_name",
                    "id",
                )
                if field_name in columns
            ),
            "id",
        )

        sort_column = getattr(
            Ground,
            default_sort_name,
        )

    if sort_order == "desc":
        statement = statement.order_by(
            sort_column.desc()
        )
    else:
        statement = statement.order_by(
            sort_column.asc()
        )

    pagination = paginate(
        statement,
        page=page,
        per_page=per_page,
        error_out=False,
    )

    return serialize_pagination(
        pagination,
        serializer=serialize_ground,
    )


def create_ground(
    *,
    user_id: int,
    payload: dict[str, Any],
) -> Ground:
    validate_ground_foreign_keys(
        payload=payload,
        user_id=user_id,
    )

    ground_data = {
        **payload,
        get_ground_owner_column_name(): user_id,
    }

    ground = Ground(
        **ground_data
    )

    db.session.add(ground)
    db.session.commit()
    db.session.refresh(ground)

    return ground


def update_ground(
    *,
    user_id: int,
    ground: Ground,
    payload: dict[str, Any],
) -> Ground:
    validate_ground_foreign_keys(
        payload=payload,
        user_id=user_id,
    )

    editable_columns = editable_ground_columns()

    for field_name, value in payload.items():
        if field_name in editable_columns:
            setattr(
                ground,
                field_name,
                value,
            )

    db.session.commit()
    db.session.refresh(ground)

    return ground


def delete_ground(
    *,
    ground: Ground,
) -> dict[str, Any]:
    columns = ground_columns()

    if "is_active" in columns:
        if ground.is_active is False:
            raise ConflictError(
                message="The Ground has already been deleted.",
                errors={
                    "ground": [
                        "This Ground is already inactive."
                    ]
                },
                code="GROUND_ALREADY_DELETED",
            )

        ground.is_active = False
        db.session.commit()

        return {
            "id": ground.id,
            "deletion_type": "archived",
        }

    ground_id = ground.id

    db.session.delete(ground)
    db.session.commit()

    return {
        "id": ground_id,
        "deletion_type": "permanent",
    }