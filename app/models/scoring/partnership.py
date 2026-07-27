from app.extensions import db
from app.models.core import BaseModel


class Partnership(BaseModel):
    """
    Stores a batting partnership within an innings.

    The partnership record will eventually be generated from BallEvent
    and finalized whenever a wicket or innings-ending event occurs.
    """

    __tablename__ = "partnerships"

    innings_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "innings.id",
        name="fk_partnerships_innings_id",
        ondelete="CASCADE",
    ),
    nullable=False,
    index=True,
)

    partnership_number = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    wicket_number = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    batter_one_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "players.id",
        name="fk_partnerships_batter_one_id",
        ondelete="RESTRICT",
    ),
    nullable=False,
    index=True,
)

    batter_two_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_partnerships_batter_two_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    total_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    legal_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    extras = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    batter_one_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    batter_two_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    fours = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    sixes = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    start_ball_sequence = db.Column(
        db.Integer,
        nullable=True,
    )

    end_ball_sequence = db.Column(
        db.Integer,
        nullable=True,
    )

    is_unbroken = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
    )

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="partnerships",
        lazy="selectin",
)

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "partnership_number",
            name="uq_partnership_innings_number",
        ),
        db.CheckConstraint(
            "partnership_number > 0",
            name="ck_partnership_number_positive",
        ),
        db.CheckConstraint(
            "wicket_number IS NULL OR wicket_number > 0",
            name="ck_partnership_wicket_positive",
        ),
        db.CheckConstraint(
            "batter_one_id != batter_two_id",
            name="ck_partnership_different_batters",
        ),
        db.CheckConstraint(
            "total_runs >= 0",
            name="ck_partnership_runs_non_negative",
        ),
        db.CheckConstraint(
            "legal_balls >= 0",
            name="ck_partnership_balls_non_negative",
        ),
        db.CheckConstraint(
            "extras >= 0",
            name="ck_partnership_extras_non_negative",
        ),
    )

    @property
    def run_rate_per_100_balls(self) -> float:
        if self.legal_balls == 0:
            return 0.0

        return round((self.total_runs / self.legal_balls) * 100, 2)

    def __repr__(self) -> str:
        return (
            f"<Partnership innings_id={self.innings_id} "
            f"number={self.partnership_number} "
            f"runs={self.total_runs}>"
        )