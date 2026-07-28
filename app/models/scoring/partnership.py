from app.extensions import db
from app.models.core import BaseModel


class Partnership(BaseModel):
    """
    Stores a batting partnership between two players in an innings.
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

    wicket_number = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    total_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    batter_one_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    batter_one_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    batter_two_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    batter_two_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    extra_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    is_unbroken = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    started_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    completed_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="partnerships",
        lazy="selectin",
    )

    batter_one = db.relationship(
        "Player",
        foreign_keys=[batter_one_id],
        back_populates="partnerships_as_batter_one",
        lazy="selectin",
    )

    batter_two = db.relationship(
        "Player",
        foreign_keys=[batter_two_id],
        back_populates="partnerships_as_batter_two",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "wicket_number",
            name="uq_partnerships_innings_wicket_number",
        ),
        db.CheckConstraint(
            "batter_one_id != batter_two_id",
            name="ck_partnerships_different_batters",
        ),
        db.CheckConstraint(
            "wicket_number > 0",
            name="ck_partnerships_wicket_number_positive",
        ),
        db.CheckConstraint(
            "total_runs >= 0",
            name="ck_partnerships_runs_non_negative",
        ),
        db.CheckConstraint(
            "total_balls >= 0",
            name="ck_partnerships_balls_non_negative",
        ),
        db.CheckConstraint(
            "batter_one_runs >= 0",
            name="ck_partnerships_batter_one_runs_non_negative",
        ),
        db.CheckConstraint(
            "batter_one_balls >= 0",
            name="ck_partnerships_batter_one_balls_non_negative",
        ),
        db.CheckConstraint(
            "batter_two_runs >= 0",
            name="ck_partnerships_batter_two_runs_non_negative",
        ),
        db.CheckConstraint(
            "batter_two_balls >= 0",
            name="ck_partnerships_batter_two_balls_non_negative",
        ),
        db.CheckConstraint(
            "extra_runs >= 0",
            name="ck_partnerships_extras_non_negative",
        ),
        db.CheckConstraint(
            """
            total_runs
            = batter_one_runs
            + batter_two_runs
            + extra_runs
            """,
            name="ck_partnerships_total_runs_consistent",
        ),
        db.CheckConstraint(
            """
            total_balls
            = batter_one_balls
            + batter_two_balls
            """,
            name="ck_partnerships_total_balls_consistent",
        ),
        db.CheckConstraint(
            """
            started_at IS NULL
            OR completed_at IS NULL
            OR completed_at >= started_at
            """,
            name="ck_partnerships_valid_times",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Partnership innings_id={self.innings_id} "
            f"wicket_number={self.wicket_number} "
            f"runs={self.total_runs}>"
        )