from app.extensions import db
from app.models.core import BaseModel


class ActivityLog(BaseModel):
    """
    Stores an audit trail for important activity within CricPro.

    The entity relationship is polymorphic:

        entity_type = "PLAYER"
        entity_id = 15

    Because entity_id may reference different database tables, it must
    not have a database ForeignKey.
    """

    __tablename__ = "activity_logs"

    # ---------------------------------------------------------------
    # Actor
    # ---------------------------------------------------------------

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_activity_logs_user_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    # ---------------------------------------------------------------
    # Action information
    # ---------------------------------------------------------------

    action = db.Column(
        db.String(60),
        nullable=False,
        index=True,
    )

    description = db.Column(
        db.Text,
        nullable=True,
    )

    severity = db.Column(
        db.String(20),
        nullable=False,
        default="INFO",
        index=True,
    )

    source = db.Column(
        db.String(40),
        nullable=False,
        default="APPLICATION",
        index=True,
    )

    is_success = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    error_message = db.Column(
        db.Text,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # Polymorphic entity information
    # ---------------------------------------------------------------

    entity_type = db.Column(
        db.String(80),
        nullable=True,
        index=True,
    )

    entity_id = db.Column(
        db.Integer,
        nullable=True,
        index=True,
    )

    entity_label = db.Column(
        db.String(200),
        nullable=True,
    )

    # ---------------------------------------------------------------
    # Change information
    # ---------------------------------------------------------------

    old_values = db.Column(
        db.JSON,
        nullable=True,
    )

    new_values = db.Column(
        db.JSON,
        nullable=True,
    )

    changed_fields = db.Column(
        db.JSON,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # Request information
    # ---------------------------------------------------------------

    request_id = db.Column(
        db.String(100),
        nullable=True,
        index=True,
    )

    session_id = db.Column(
        db.String(100),
        nullable=True,
        index=True,
    )

    route = db.Column(
        db.String(255),
        nullable=True,
    )

    http_method = db.Column(
        db.String(10),
        nullable=True,
    )

    status_code = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    duration_ms = db.Column(
        db.Integer,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # Client information
    # ---------------------------------------------------------------

    ip_address = db.Column(
        db.String(45),
        nullable=True,
    )

    user_agent = db.Column(
        db.String(500),
        nullable=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="activity_logs",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Constraints and indexes
    # ---------------------------------------------------------------

    __table_args__ = (
        db.Index(
            "ix_activity_logs_entity",
            "entity_type",
            "entity_id",
        ),
        db.Index(
            "ix_activity_logs_user_action",
            "user_id",
            "action",
        ),
        db.Index(
            "ix_activity_logs_request_session",
            "request_id",
            "session_id",
        ),
        db.CheckConstraint(
            """
            entity_id IS NULL
            OR entity_id > 0
            """,
            name="ck_activity_logs_entity_id_positive",
        ),
        db.CheckConstraint(
            """
            (
                entity_type IS NULL
                AND entity_id IS NULL
            )
            OR entity_type IS NOT NULL
            """,
            name="ck_activity_logs_entity_type_required",
        ),
        db.CheckConstraint(
            """
            severity IN (
                'DEBUG',
                'INFO',
                'WARNING',
                'ERROR',
                'CRITICAL'
            )
            """,
            name="ck_activity_logs_valid_severity",
        ),
        db.CheckConstraint(
            """
            source IN (
                'APPLICATION',
                'API',
                'AUTHENTICATION',
                'SCORING',
                'DATABASE',
                'SYSTEM',
                'IMPORT',
                'EXPORT'
            )
            """,
            name="ck_activity_logs_valid_source",
        ),
        db.CheckConstraint(
            """
            http_method IS NULL
            OR http_method IN (
                'GET',
                'POST',
                'PUT',
                'PATCH',
                'DELETE',
                'OPTIONS',
                'HEAD'
            )
            """,
            name="ck_activity_logs_valid_http_method",
        ),
        db.CheckConstraint(
            """
            status_code IS NULL
            OR (
                status_code >= 100
                AND status_code <= 599
            )
            """,
            name="ck_activity_logs_valid_status_code",
        ),
        db.CheckConstraint(
            """
            duration_ms IS NULL
            OR duration_ms >= 0
            """,
            name="ck_activity_logs_duration_non_negative",
        ),
        db.CheckConstraint(
            """
            is_success = 1
            OR error_message IS NOT NULL
            """,
            name="ck_activity_logs_failure_has_error",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<ActivityLog id={self.id} "
            f"user_id={self.user_id} "
            f"action='{self.action}' "
            f"entity='{self.entity_type}:{self.entity_id}' "
            f"success={self.is_success}>"
        )