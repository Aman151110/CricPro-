from app.extensions import db
from app.models.core import BaseModel


class BowlingInnings(BaseModel):
    """
    Stores one player's bowling performance in a match innings.

    Bowler runs conceded should exclude byes and leg-byes according
    to normal cricket scoring rules.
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
    balls_bowled = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    maidens = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    runs_conceded = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    wickets = db.Column(
        db.Integer,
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

    is_current_bowler = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_finalized = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="bowling_scorecards",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "player_id",
            name="uq_bowling_innings_player",
        ),
        db.CheckConstraint(
            "balls_bowled >= 0",
            name="ck_bowling_balls_non_negative",
        ),
        db.CheckConstraint(
            "maidens >= 0",
            name="ck_bowling_maidens_non_negative",
        ),
        db.CheckConstraint(
            "runs_conceded >= 0",
            name="ck_bowling_runs_non_negative",
        ),
        db.CheckConstraint(
            "wickets >= 0",
            name="ck_bowling_wickets_non_negative",
        ),
        db.CheckConstraint(
            "dot_balls >= 0",
            name="ck_bowling_dot_balls_non_negative",
        ),
        db.CheckConstraint(
            "wides >= 0",
            name="ck_bowling_wides_non_negative",
        ),
        db.CheckConstraint(
            "no_balls >= 0",
            name="ck_bowling_no_balls_non_negative",
        ),
    )

    @property
    def economy_rate(self) -> float:
        """
        Temporary six-ball-over economy calculation.

        Once ORM relationships are added, this calculation will use
        Innings.balls_per_over so custom formats remain fully supported.
        """

        if self.balls_bowled == 0:
            return 0.0

        return round(
            (self.runs_conceded * 6) / self.balls_bowled,
            2,
        )

    @property
    def bowling_average(self) -> float:
        if self.wickets == 0:
            return 0.0

        return round(self.runs_conceded / self.wickets, 2)

    @property
    def bowling_strike_rate(self) -> float:
        if self.wickets == 0:
            return 0.0

        return round(self.balls_bowled / self.wickets, 2)

    def __repr__(self) -> str:
        return (
            f"<BowlingInnings player_id={self.player_id} "
            f"wickets={self.wickets} runs={self.runs_conceded}>"
        )