from app.extensions import db
from app.models.core import BaseModel


class PlayerBattingStatistics(BaseModel):
    """
    Stores aggregated batting statistics for a player in one match format.

    These values must be calculated from BattingInnings and BallEvent.
    They must never be entered manually by users.
    """

    __tablename__ = "player_batting_statistics"

    player_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "players.id",
        name="fk_player_batting_statistics_player_id",
        ondelete="RESTRICT",
    ),
    nullable=False,
    index=True,
)

    match_format_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "match_formats.id",
            name="fk_player_batting_statistics_match_format_id",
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

    not_outs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    balls_faced = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    highest_score = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    highest_score_not_out = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    hundreds = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    fifties = db.Column(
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

    ducks = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    dot_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    __table_args__ = (
        db.UniqueConstraint(
            "player_id",
            "match_format_id",
            name="uq_player_batting_statistics_format",
        ),
        db.CheckConstraint(
            "matches >= 0",
            name="ck_player_batting_matches_non_negative",
        ),
        db.CheckConstraint(
            "innings >= 0",
            name="ck_player_batting_innings_non_negative",
        ),
        db.CheckConstraint(
            "not_outs >= 0",
            name="ck_player_batting_not_outs_non_negative",
        ),
        db.CheckConstraint(
            "not_outs <= innings",
            name="ck_player_batting_not_outs_within_innings",
        ),
        db.CheckConstraint(
            "runs >= 0",
            name="ck_player_batting_runs_non_negative",
        ),
        db.CheckConstraint(
            "balls_faced >= 0",
            name="ck_player_batting_balls_non_negative",
        ),
        db.CheckConstraint(
            "highest_score >= 0",
            name="ck_player_batting_highest_score_non_negative",
        ),
        db.CheckConstraint(
            "hundreds >= 0",
            name="ck_player_batting_hundreds_non_negative",
        ),
        db.CheckConstraint(
            "fifties >= 0",
            name="ck_player_batting_fifties_non_negative",
        ),
        db.CheckConstraint(
            "fours >= 0",
            name="ck_player_batting_fours_non_negative",
        ),
        db.CheckConstraint(
            "sixes >= 0",
            name="ck_player_batting_sixes_non_negative",
        ),
        db.CheckConstraint(
            "ducks >= 0",
            name="ck_player_batting_ducks_non_negative",
        ),
        db.CheckConstraint(
            "dot_balls >= 0",
            name="ck_player_batting_dot_balls_non_negative",
        ),
    )

    @property
    def dismissals(self) -> int:
        return self.innings - self.not_outs

    @property
    def batting_average(self) -> float:
        if self.dismissals == 0:
            return 0.0

        return round(self.runs / self.dismissals, 2)

    @property
    def strike_rate(self) -> float:
        if self.balls_faced == 0:
            return 0.0

        return round((self.runs / self.balls_faced) * 100, 2)

    @property
    def highest_score_display(self) -> str:
        suffix = "*" if self.highest_score_not_out else ""
        return f"{self.highest_score}{suffix}"

    def __repr__(self) -> str:
        return (
            f"<PlayerBattingStatistics player_id={self.player_id} "
            f"format_id={self.match_format_id} runs={self.runs}>"
        )