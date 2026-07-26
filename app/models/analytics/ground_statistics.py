
from app.extensions import db
from app.models.core import BaseModel


class GroundStatistics(BaseModel):
    """
    Stores aggregated statistics for a ground in one match format.

    All values are calculated from completed matches, innings, and
    BallEvent records. They must never be entered manually.
    """

    __tablename__ = "ground_statistics"

    ground_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "grounds.id",
        name="fk_ground_statistics_ground_id",
        ondelete="RESTRICT",
    ),
    nullable=False,
    index=True,
)

    match_format_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "match_formats.id",
            name="fk_ground_statistics_match_format_id",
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

    completed_matches = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    batting_first_wins = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    chasing_wins = db.Column(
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

    abandoned_matches = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_runs = db.Column(
        db.BigInteger,
        nullable=False,
        default=0,
    )

    total_wickets = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_legal_balls = db.Column(
        db.BigInteger,
        nullable=False,
        default=0,
    )

    total_fours = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_sixes = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    first_innings_count = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_first_innings_runs = db.Column(
        db.BigInteger,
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

    highest_successful_chase = db.Column(
        db.Integer,
        nullable=True,
    )

    lowest_successful_defence = db.Column(
        db.Integer,
        nullable=True,
    )

    toss_winners_chose_batting = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    toss_winners_chose_bowling = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    toss_winner_match_wins = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    __table_args__ = (
        db.UniqueConstraint(
            "ground_id",
            "match_format_id",
            name="uq_ground_statistics_format",
        ),
        db.CheckConstraint(
            "matches_played >= 0",
            name="ck_ground_statistics_matches_non_negative",
        ),
        db.CheckConstraint(
            "completed_matches >= 0",
            name="ck_ground_statistics_completed_non_negative",
        ),
        db.CheckConstraint(
            "completed_matches <= matches_played",
            name="ck_ground_statistics_completed_within_matches",
        ),
        db.CheckConstraint(
            "batting_first_wins >= 0",
            name="ck_ground_statistics_batting_wins_non_negative",
        ),
        db.CheckConstraint(
            "chasing_wins >= 0",
            name="ck_ground_statistics_chasing_wins_non_negative",
        ),
        db.CheckConstraint(
            "matches_tied >= 0",
            name="ck_ground_statistics_ties_non_negative",
        ),
        db.CheckConstraint(
            "no_results >= 0",
            name="ck_ground_statistics_no_results_non_negative",
        ),
        db.CheckConstraint(
            "abandoned_matches >= 0",
            name="ck_ground_statistics_abandoned_non_negative",
        ),
        db.CheckConstraint(
            "total_runs >= 0",
            name="ck_ground_statistics_runs_non_negative",
        ),
        db.CheckConstraint(
            "total_wickets >= 0",
            name="ck_ground_statistics_wickets_non_negative",
        ),
        db.CheckConstraint(
            "total_legal_balls >= 0",
            name="ck_ground_statistics_balls_non_negative",
        ),
        db.CheckConstraint(
            "total_fours >= 0",
            name="ck_ground_statistics_fours_non_negative",
        ),
        db.CheckConstraint(
            "total_sixes >= 0",
            name="ck_ground_statistics_sixes_non_negative",
        ),
        db.CheckConstraint(
            "first_innings_count >= 0",
            name="ck_ground_statistics_first_innings_non_negative",
        ),
        db.CheckConstraint(
            "total_first_innings_runs >= 0",
            name="ck_ground_statistics_first_runs_non_negative",
        ),
        db.CheckConstraint(
            "highest_team_score >= 0",
            name="ck_ground_statistics_highest_score_non_negative",
        ),
        db.CheckConstraint(
            """
            lowest_completed_team_score IS NULL
            OR lowest_completed_team_score >= 0
            """,
            name="ck_ground_statistics_lowest_score_non_negative",
        ),
        db.CheckConstraint(
            """
            highest_successful_chase IS NULL
            OR highest_successful_chase >= 0
            """,
            name="ck_ground_statistics_highest_chase_non_negative",
        ),
        db.CheckConstraint(
            """
            lowest_successful_defence IS NULL
            OR lowest_successful_defence >= 0
            """,
            name="ck_ground_statistics_lowest_defence_non_negative",
        ),
        db.CheckConstraint(
            "toss_winners_chose_batting >= 0",
            name="ck_ground_statistics_toss_batting_non_negative",
        ),
        db.CheckConstraint(
            "toss_winners_chose_bowling >= 0",
            name="ck_ground_statistics_toss_bowling_non_negative",
        ),
        db.CheckConstraint(
            "toss_winner_match_wins >= 0",
            name="ck_ground_statistics_toss_wins_non_negative",
        ),
    )

    @property
    def average_first_innings_score(self) -> float:
        if self.first_innings_count == 0:
            return 0.0

        return round(
            self.total_first_innings_runs / self.first_innings_count,
            2,
        )

    @property
    def batting_first_win_percentage(self) -> float:
        if self.completed_matches == 0:
            return 0.0

        return round(
            (self.batting_first_wins / self.completed_matches) * 100,
            2,
        )

    @property
    def chasing_win_percentage(self) -> float:
        if self.completed_matches == 0:
            return 0.0

        return round(
            (self.chasing_wins / self.completed_matches) * 100,
            2,
        )

    @property
    def toss_win_match_percentage(self) -> float:
        if self.completed_matches == 0:
            return 0.0

        return round(
            (self.toss_winner_match_wins / self.completed_matches) * 100,
            2,
        )

    def __repr__(self) -> str:
        return (
            f"<GroundStatistics ground_id={self.ground_id} "
            f"format_id={self.match_format_id} "
            f"matches={self.matches_played}>"
        )