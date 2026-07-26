from app.extensions import db
from app.models.core import BaseModel


class TournamentGroup(BaseModel):
    """
    Represents a group inside a tournament stage.

    Examples:
        Group A
        Group B
        Super Six
    """

    __tablename__ = "tournament_groups"

    tournament_stage_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "tournament_stages.id",
        name="fk_tournament_groups_tournament_stage_id",
        ondelete="CASCADE",
    ),
    nullable=False,
    index=True,
)

    name = db.Column(
        db.String(100),
        nullable=False,
    )

    code = db.Column(
        db.String(30),
        nullable=False,
    )

    group_number = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    qualifiers_count = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    display_order = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    is_completed = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_stage_id",
            "code",
            name="uq_tournament_group_stage_code",
        ),
        db.UniqueConstraint(
            "tournament_stage_id",
            "group_number",
            name="uq_tournament_group_stage_number",
        ),
        db.CheckConstraint(
            "group_number > 0",
            name="ck_tournament_group_number_positive",
        ),
        db.CheckConstraint(
            "qualifiers_count IS NULL OR qualifiers_count > 0",
            name="ck_tournament_group_qualifiers_positive",
        ),
        db.CheckConstraint(
            "display_order >= 0",
            name="ck_tournament_group_order_non_negative",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<TournamentGroup "
            f"stage_id={self.tournament_stage_id} "
            f"code='{self.code}'>"
        )