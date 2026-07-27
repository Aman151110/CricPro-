from app.extensions import db
from app.models.core import BaseModel


class TournamentStage(BaseModel):
    """
    Represents a stage within a TournamentEdition.

    Examples:
        League Stage
        Group Stage
        Quarter-finals
        Semi-finals
        Final
    """

    __tablename__ = "tournament_stages"

    tournament_edition_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_editions.id",
            name="fk_tournament_stages_tournament_edition_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    name = db.Column(
        db.String(100),
        nullable=False,
    )

    short_name = db.Column(
        db.String(30),
        nullable=True,
    )

    stage_number = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    stage_type = db.Column(
        db.String(30),
        nullable=False,
    )

    start_date = db.Column(
        db.Date,
        nullable=True,
    )

    end_date = db.Column(
        db.Date,
        nullable=True,
    )

    matches_per_team = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    qualifiers_count = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    is_knockout = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_completed = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    display_order = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    tournament_edition = db.relationship(
        "TournamentEdition",
        foreign_keys=[tournament_edition_id],
        back_populates="stages",
        lazy="selectin",
    )

    groups = db.relationship(
        "TournamentGroup",
        foreign_keys="TournamentGroup.tournament_stage_id",
        back_populates="tournament_stage",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_edition_id",
            "stage_number",
            name="uq_tournament_stage_edition_number",
        ),
        db.UniqueConstraint(
            "tournament_edition_id",
            "name",
            name="uq_tournament_stage_edition_name",
        ),
        db.CheckConstraint(
            "stage_number > 0",
            name="ck_tournament_stage_number_positive",
        ),
        db.CheckConstraint(
            "matches_per_team IS NULL OR matches_per_team > 0",
            name="ck_tournament_stage_matches_positive",
        ),
        db.CheckConstraint(
            "qualifiers_count IS NULL OR qualifiers_count > 0",
            name="ck_tournament_stage_qualifiers_positive",
        ),
        db.CheckConstraint(
            "display_order >= 0",
            name="ck_tournament_stage_order_non_negative",
        ),
        db.CheckConstraint(
            """
            start_date IS NULL
            OR end_date IS NULL
            OR end_date >= start_date
            """,
            name="ck_tournament_stage_valid_dates",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<TournamentStage "
            f"edition_id={self.tournament_edition_id} "
            f"number={self.stage_number} "
            f"name='{self.name}'>"
        )