from app.extensions import db
from app.models.core import BaseModel


class Innings(BaseModel):
    """
    Represents one innings of a cricket match.

    Runs, wickets, extras, and legal-ball totals are stored as an
    innings snapshot. BallEvent remains the primary scoring source.
    """

    __tablename__ = "innings"

    cricket_match_id = db.Column(
    db.Integer,
    db.ForeignKey(
    "matches.id",
    name="fk_innings_cricket_match_id",
    ondelete="CASCADE",
    ),
    nullable=False,
    index=True,
)

    batting_team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_innings_batting_team_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    bowling_team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_innings_bowling_team_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
)

    innings_number = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    balls_per_over = db.Column(
        db.SmallInteger,
        nullable=False,
        default=6,
    )

    target_runs = db.Column(
        db.Integer,
        nullable=True,
    )

    total_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    wickets_lost = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    legal_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_extras = db.Column(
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

    byes = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    leg_byes = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    penalty_runs = db.Column(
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

    is_completed = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_declared = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_forfeited = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_follow_on = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_super_over = db.Column(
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

    __table_args__ = (
        db.UniqueConstraint(
            "cricket_match_id",
            "innings_number",
            name="uq_innings_match_number",
        ),
        db.CheckConstraint(
            "batting_team_id != bowling_team_id",
            name="ck_innings_different_teams",
        ),
        db.CheckConstraint(
            "innings_number > 0",
            name="ck_innings_number_positive",
        ),
        db.CheckConstraint(
            "balls_per_over > 0",
            name="ck_innings_balls_per_over_positive",
        ),
        db.CheckConstraint(
            "total_runs >= 0",
            name="ck_innings_total_runs_non_negative",
        ),
        db.CheckConstraint(
            "wickets_lost >= 0",
            name="ck_innings_wickets_non_negative",
        ),
        db.CheckConstraint(
            "legal_balls >= 0",
            name="ck_innings_legal_balls_non_negative",
        ),
        db.CheckConstraint(
            "total_extras >= 0",
            name="ck_innings_extras_non_negative",
        ),
        db.CheckConstraint(
            "target_runs IS NULL OR target_runs > 0",
            name="ck_innings_target_positive",
        ),
    )

    @property
    def overs(self) -> str:
        """
        Return cricket over notation.

        Example:
            32 legal balls with six-ball overs -> "5.2"
        """

        completed_overs, remaining_balls = divmod(
            self.legal_balls,
            self.balls_per_over,
        )

        return f"{completed_overs}.{remaining_balls}"

    @property
    def score(self) -> str:
        return f"{self.total_runs}/{self.wickets_lost}"

    def __repr__(self) -> str:
        return (
            f"<Innings match_id={self.cricket_match_id} "
            f"number={self.innings_number} "
            f"score={self.score}>"
        )