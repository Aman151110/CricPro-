from app.extensions import db
from app.models.core import BaseModel


class PlayerBowlingStatistics(BaseModel):
    """
    Stores aggregated bowling statistics for a player in one match format.

    These values are derived from BowlingInnings and BallEvent.
    """

    __tablename__ = "player_bowling_statistics"

    player_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "players.id",
        name="fk_player_bowling_statistics_player_id",
        ondelete="RESTRICT",
    ),
    nullable=False,
    index=True,
)

    match_format_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "match_formats.id",
            name="fk_player_bowling_statistics_match_format_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    matches = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    innings = db.Column(
        db.Integer,
        nullable=False,
        default=0,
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

    four_wicket_hauls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    five_wicket_hauls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    ten_wicket_match_hauls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    best_innings_wickets = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    best_innings_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    best_match_wickets = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    best_match_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    __table_args__ = (
        db.UniqueConstraint(
            "player_id",
            "match_format_id",
            name="uq_player_bowling_statistics_format",
        ),
        db.CheckConstraint(
            "matches >= 0",
            name="ck_player_bowling_matches_non_negative",
        ),
        db.CheckConstraint(
            "innings >= 0",
            name="ck_player_bowling_innings_non_negative",
        ),
        db.CheckConstraint(
            "balls_bowled >= 0",
            name="ck_player_bowling_balls_non_negative",
        ),
        db.CheckConstraint(
            "maidens >= 0",
            name="ck_player_bowling_maidens_non_negative",
        ),
        db.CheckConstraint(
            "runs_conceded >= 0",
            name="ck_player_bowling_runs_non_negative",
        ),
        db.CheckConstraint(
            "wickets >= 0",
            name="ck_player_bowling_wickets_non_negative",
        ),
        db.CheckConstraint(
            "dot_balls >= 0",
            name="ck_player_bowling_dot_balls_non_negative",
        ),
        db.CheckConstraint(
            "wides >= 0",
            name="ck_player_bowling_wides_non_negative",
        ),
        db.CheckConstraint(
            "no_balls >= 0",
            name="ck_player_bowling_no_balls_non_negative",
        ),
        db.CheckConstraint(
            "four_wicket_hauls >= 0",
            name="ck_player_bowling_four_wicket_hauls_non_negative",
        ),
        db.CheckConstraint(
            "five_wicket_hauls >= 0",
            name="ck_player_bowling_five_wicket_hauls_non_negative",
        ),
        db.CheckConstraint(
            "ten_wicket_match_hauls >= 0",
            name="ck_player_bowling_ten_wicket_hauls_non_negative",
        ),
        db.CheckConstraint(
            "best_innings_wickets >= 0",
            name="ck_player_bowling_best_innings_wickets_non_negative",
        ),
        db.CheckConstraint(
            "best_innings_runs >= 0",
            name="ck_player_bowling_best_innings_runs_non_negative",
        ),
        db.CheckConstraint(
            "best_match_wickets >= 0",
            name="ck_player_bowling_best_match_wickets_non_negative",
        ),
        db.CheckConstraint(
            "best_match_runs >= 0",
            name="ck_player_bowling_best_match_runs_non_negative",
        ),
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

    @property
    def economy_rate(self) -> float:
        """
        Temporary six-ball-over calculation.

        During the ORM phase, MatchFormat.balls_per_over will be used.
        """

        if self.balls_bowled == 0:
            return 0.0

        return round(
            (self.runs_conceded * 6) / self.balls_bowled,
            2,
        )

    @property
    def best_innings_figures(self) -> str:
        return f"{self.best_innings_wickets}/{self.best_innings_runs}"

    @property
    def best_match_figures(self) -> str:
        return f"{self.best_match_wickets}/{self.best_match_runs}"

    def __repr__(self) -> str:
        return (
            f"<PlayerBowlingStatistics player_id={self.player_id} "
            f"format_id={self.match_format_id} wickets={self.wickets}>"
        )