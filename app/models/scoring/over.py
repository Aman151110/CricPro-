from app.extensions import db
from app.models.core import BaseModel


class Over(BaseModel):
    """
    Represents one over in a cricket innings.

    BallEvent stores individual deliveries, while this model stores the
    summarized state of the complete or currently active over.
    """

    __tablename__ = "overs"

    innings_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "innings.id",
            name="fk_overs_innings_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    bowler_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_overs_bowler_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    # Store the first over as 1, second over as 2, and so on.
    over_number = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    legal_balls = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    total_deliveries = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    batter_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    extra_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    total_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    wickets = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    is_maiden = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_completed = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    started_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    completed_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    notes = db.Column(
        db.Text,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="overs",
        lazy="selectin",
    )

    bowler = db.relationship(
        "Player",
        foreign_keys=[bowler_id],
        back_populates="bowled_overs",
        lazy="selectin",
    )

    ball_events = db.relationship(
        "BallEvent",
        foreign_keys="BallEvent.over_id",
        back_populates="over",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "over_number",
            name="uq_overs_innings_over_number",
        ),
        db.CheckConstraint(
            "over_number > 0",
            name="ck_overs_number_positive",
        ),
        db.CheckConstraint(
            "legal_balls >= 0",
            name="ck_overs_legal_balls_non_negative",
        ),
        db.CheckConstraint(
            "total_deliveries >= 0",
            name="ck_overs_total_deliveries_non_negative",
        ),
        db.CheckConstraint(
            "legal_balls <= total_deliveries",
            name="ck_overs_legal_balls_not_above_deliveries",
        ),
        db.CheckConstraint(
            "batter_runs >= 0",
            name="ck_overs_batter_runs_non_negative",
        ),
        db.CheckConstraint(
            "extra_runs >= 0",
            name="ck_overs_extra_runs_non_negative",
        ),
        db.CheckConstraint(
            "total_runs >= 0",
            name="ck_overs_total_runs_non_negative",
        ),
        db.CheckConstraint(
            "total_runs = batter_runs + extra_runs",
            name="ck_overs_total_runs_consistent",
        ),
        db.CheckConstraint(
            "wickets >= 0",
            name="ck_overs_wickets_non_negative",
        ),
        db.CheckConstraint(
            """
            started_at IS NULL
            OR completed_at IS NULL
            OR completed_at >= started_at
            """,
            name="ck_overs_valid_times",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Over id={self.id} "
            f"innings_id={self.innings_id} "
            f"over_number={self.over_number} "
            f"runs={self.total_runs} "
            f"wickets={self.wickets}>"
        )