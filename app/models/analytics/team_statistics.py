from app.extensions import db
from app.models.core import BaseModel


class TeamStatistics(BaseModel):
    """
    Stores aggregated team statistics for one match format.

    The values are recalculated from completed matches and innings.
    """

    __tablename__ = "team_statistics"

    team_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "teams.id",
        name="fk_team_statistics_team_id",
        ondelete="RESTRICT",
    ),
    nullable=False,
    index=True,
)

    match_format_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "match_formats.id",
            name="fk_team_statistics_match_format_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    matches_played = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    matches_won = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    matches_lost = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    matches_tied = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    no_results = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    matches_abandoned = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    runs_scored = db.Column(
        db.BigInteger,
        nullable=False,
        default=0,
    )

    runs_conceded = db.Column(
        db.BigInteger,
        nullable=False,
        default=0,
    )

    wickets_lost = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    wickets_taken = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    highest_team_score = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    lowest_completed_team_score = db.Column(
        db.Integer,
        nullable=True,
    )

    successful_run_chases = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    successful_defences = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    __table_args__ = (
        db.UniqueConstraint(
            "team_id",
            "match_format_id",
            name="uq_team_statistics_format",
        ),
        db.CheckConstraint(
            "matches_played >= 0",
            name="ck_team_statistics_matches_non_negative",
        ),
        db.CheckConstraint(
            "matches_won >= 0",
            name="ck_team_statistics_wins_non_negative",
        ),
        db.CheckConstraint(
            "matches_lost >= 0",
            name="ck_team_statistics_losses_non_negative",
        ),
        db.CheckConstraint(
            "matches_tied >= 0",
            name="ck_team_statistics_ties_non_negative",
        ),
        db.CheckConstraint(
            "no_results >= 0",
            name="ck_team_statistics_no_results_non_negative",
        ),
        db.CheckConstraint(
            "matches_abandoned >= 0",
            name="ck_team_statistics_abandoned_non_negative",
        ),
        db.CheckConstraint(
            "runs_scored >= 0",
            name="ck_team_statistics_runs_scored_non_negative",
        ),
        db.CheckConstraint(
            "runs_conceded >= 0",
            name="ck_team_statistics_runs_conceded_non_negative",
        ),
        db.CheckConstraint(
            "wickets_lost >= 0",
            name="ck_team_statistics_wickets_lost_non_negative",
        ),
        db.CheckConstraint(
            "wickets_taken >= 0",
            name="ck_team_statistics_wickets_taken_non_negative",
        ),
        db.CheckConstraint(
            "highest_team_score >= 0",
            name="ck_team_statistics_highest_score_non_negative",
        ),
        db.CheckConstraint(
            """
            lowest_completed_team_score IS NULL
            OR lowest_completed_team_score >= 0
            """,
            name="ck_team_statistics_lowest_score_non_negative",
        ),
        db.CheckConstraint(
            "successful_run_chases >= 0",
            name="ck_team_statistics_chases_non_negative",
        ),
        db.CheckConstraint(
            "successful_defences >= 0",
            name="ck_team_statistics_defences_non_negative",
        ),
    )

    @property
    def win_percentage(self) -> float:
        if self.matches_played == 0:
            return 0.0

        return round(
            (self.matches_won / self.matches_played) * 100,
            2,
        )

    @property
    def loss_percentage(self) -> float:
        if self.matches_played == 0:
            return 0.0

        return round(
            (self.matches_lost / self.matches_played) * 100,
            2,
        )

    @property
    def run_difference(self) -> int:
        return self.runs_scored - self.runs_conceded

    def __repr__(self) -> str:
        return (
            f"<TeamStatistics team_id={self.team_id} "
            f"format_id={self.match_format_id} "
            f"record={self.matches_won}-{self.matches_lost}>"
        )