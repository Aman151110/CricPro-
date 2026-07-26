from app.extensions import db
from app.models.core import BaseModel


class ActivityLog(BaseModel):
    """
    Stores an immutable audit trail of important application activity.

    Examples:
        CREATE_PLAYER
        UPDATE_TEAM
        RECORD_BALL
        CORRECT_BALL
        VOID_BALL
        CHANGE_MATCH_STATUS
        LOGIN
        LOGOUT

    This model records who performed an action and what changed.
    It does not replace domain models such as BallEvent.
    """

    __tablename__ = "activity_logs"

    actor_user_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "users.id",
        name="fk_activity_logs_actor_user_id",
        ondelete="SET NULL",
    ),
    nullable=True,
    index=True,
)

    action = db.Column(
        db.String(50),
        nullable=False,
        index=True,
    )

    category = db.Column(
        db.String(30),
        nullable=False,
        default="GENERAL",
        index=True,
    )

    source = db.Column(
        db.String(30),
        nullable=False,
        default="WEB",
    )

    entity_type = db.Column(
        db.String(100),
        nullable=True,
        index=True,
    )

    entity_id = db.Column(
        db.Integer,
        nullable=True,
        index=True,
    )

    cricket_match_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "matches.id",
        name="fk_activity_logs_cricket_match_id",
        ondelete="SET NULL",
    ),
    nullable=True,
    index=True,
)

    description = db.Column(
        db.Text,
        nullable=True,
    )

    previous_data = db.Column(
        db.JSON,
        nullable=True,
    )

    new_data = db.Column(
        db.JSON,
        nullable=True,
    )

    additional_data = db.Column(
        db.JSON,
        nullable=True,
    )

    request_id = db.Column(
        db.String(100),
        nullable=True,
        index=True,
    )

    session_id = db.Column(
        db.String(100),
        nullable=True,
    )

    ip_address = db.Column(
        db.String(45),
        nullable=True,
    )

    user_agent = db.Column(
        db.Text,
        nullable=True,
    )

    is_successful = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    error_message = db.Column(
        db.Text,
        nullable=True,
    )

    __table_args__ = (
        db.Index(
            "ix_activity_logs_entity",
            "entity_type",
            "entity_id",
        ),
        db.Index(
            "ix_activity_logs_actor_action",
            "actor_user_id",
            "action",
        ),
        db.Index(
            "ix_activity_logs_match_action",
            "cricket_match_id",
            "action",
        ),
        db.CheckConstraint(
            "actor_user_id IS NULL OR actor_user_id > 0",
            name="ck_activity_log_actor_positive",
        ),
        db.CheckConstraint(
            "entity_id IS NULL OR entity_id > 0",
            name="ck_activity_log_entity_id_positive",
        ),
        db.CheckConstraint(
            "cricket_match_id IS NULL OR cricket_match_id > 0",
            name="ck_activity_log_match_id_positive",
        ),
    )

    @property
    def entity_reference(self) -> str | None:
        if not self.entity_type:
            return None

        if self.entity_id is None:
            return self.entity_type

        return f"{self.entity_type}:{self.entity_id}"

    def __repr__(self) -> str:
        return (
            f"<ActivityLog "
            f"actor_user_id={self.actor_user_id} "
            f"action='{self.action}' "
            f"entity='{self.entity_reference}'>"
        )