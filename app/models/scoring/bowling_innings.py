from app.extensions import db
from app.models.core import BaseModel


class BowlingInnings(BaseModel):
    """
    Stores one bowler's figures for a particular innings.
    """

    __tablename__ = "bowling_innings"

    innings_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "innings.id",
            name="fk_bowling_innings_innings_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_bowling_innings_player_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    legal_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_deliveries = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    maidens = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    runs_conceded = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    wickets = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    dot_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    wides = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    no_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    fours_conceded = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    sixes_conceded = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    economy_rate = db.Column(
        db.Numeric(8, 2),
        nullable=False,
        default=0,
    )

    bowling_average = db.Column(
        db.Numeric(8, 2),
        nullable=True,
    )

    bowling_strike_rate = db.Column(
        db.Numeric(8, 2),
        nullable=True,
    )

    is_current_bowler = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="bowling_scorecards",
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        back_populates="bowling_scorecard_entries",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "player_id",
            name="uq_bowling_innings_innings_player",
        ),
        db.CheckConstraint(
            "legal_balls >= 0",
            name="ck_bowling_innings_legal_balls_non_negative",
        ),
        db.CheckConstraint(
            "total_deliveries >= 0",
            name="ck_bowling_innings_deliveries_non_negative",
        ),
        db.CheckConstraint(
            "legal_balls <= total_deliveries",
            name="ck_bowling_innings_legal_not_above_total",
        ),
        db.CheckConstraint(
            "maidens >= 0",
            name="ck_bowling_innings_maidens_non_negative",
        ),
        db.CheckConstraint(
            "runs_conceded >= 0",
            name="ck_bowling_innings_runs_non_negative",
        ),
        db.CheckConstraint(
            "wickets >= 0",
            name="ck_bowling_innings_wickets_non_negative",
        ),
        db.CheckConstraint(
            "dot_balls >= 0",
            name="ck_bowling_innings_dots_non_negative",
        ),
        db.CheckConstraint(
            "dot_balls <= legal_balls",
            name="ck_bowling_innings_dots_not_above_legal_balls",
        ),
        db.CheckConstraint(
            "wides >= 0",
            name="ck_bowling_innings_wides_non_negative",
        ),
        db.CheckConstraint(
            "no_balls >= 0",
            name="ck_bowling_innings_no_balls_non_negative",
        ),
        db.CheckConstraint(
            "fours_conceded >= 0",
            name="ck_bowling_innings_fours_non_negative",
        ),
        db.CheckConstraint(
            "sixes_conceded >= 0",
            name="ck_bowling_innings_sixes_non_negative",
        ),
        db.CheckConstraint(
            "economy_rate >= 0",
            name="ck_bowling_innings_economy_non_negative",
        ),
        db.CheckConstraint(
            """
            bowling_average IS NULL
            OR bowling_average >= 0
            """,
            name="ck_bowling_innings_average_non_negative",
        ),
        db.CheckConstraint(
            """
            bowling_strike_rate IS NULL
            OR bowling_strike_rate >= 0
            """,
            name="ck_bowling_innings_strike_rate_non_negative",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<BowlingInnings innings_id={self.innings_id} "
            f"player_id={self.player_id} "
            f"runs={self.runs_conceded} "
            f"wickets={self.wickets}>"
        )