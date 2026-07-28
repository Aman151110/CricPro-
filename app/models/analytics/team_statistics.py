from app.extensions import db
from app.models.core import BaseModel


class TeamStatistics(BaseModel):
    """
    Stores a team's career statistics for one match format.
    """

    __tablename__ = "team_statistics"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_team_statistics_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_team_statistics_team_id",
            ondelete="CASCADE",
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

    matches_played = db.Column(db.Integer, nullable=False, default=0)
    matches_won = db.Column(db.Integer, nullable=False, default=0)
    matches_lost = db.Column(db.Integer, nullable=False, default=0)
    matches_tied = db.Column(db.Integer, nullable=False, default=0)
    no_results = db.Column(db.Integer, nullable=False, default=0)

    win_percentage = db.Column(
        db.Numeric(8, 2),
        nullable=False,
        default=0,
    )

    tosses_won = db.Column(db.Integer, nullable=False, default=0)
    batting_first_wins = db.Column(db.Integer, nullable=False, default=0)
    chasing_wins = db.Column(db.Integer, nullable=False, default=0)

    total_runs_scored = db.Column(db.Integer, nullable=False, default=0)
    total_runs_conceded = db.Column(db.Integer, nullable=False, default=0)

    wickets_lost = db.Column(db.Integer, nullable=False, default=0)
    wickets_taken = db.Column(db.Integer, nullable=False, default=0)

    highest_team_score = db.Column(db.Integer, nullable=False, default=0)

    lowest_completed_score = db.Column(
        db.Integer,
        nullable=True,
    )

    largest_win_by_runs = db.Column(db.Integer, nullable=False, default=0)
    largest_win_by_wickets = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    current_winning_streak = db.Column(db.Integer, nullable=False, default=0)
    longest_winning_streak = db.Column(db.Integer, nullable=False, default=0)

    last_recalculated_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        backref=db.backref(
            "team_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    team = db.relationship(
        "Team",
        foreign_keys=[team_id],
        backref=db.backref(
            "format_statistics_entries",
            lazy="selectin",
            cascade="all, delete-orphan",
            passive_deletes=True,
        ),
        lazy="selectin",
    )

    match_format = db.relationship(
        "MatchFormat",
        foreign_keys=[match_format_id],
        backref=db.backref(
            "team_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "team_id",
            "match_format_id",
            name="uq_team_statistics_team_format",
        ),
        db.CheckConstraint(
            """
            matches_played >= 0
            AND matches_won >= 0
            AND matches_lost >= 0
            AND matches_tied >= 0
            AND no_results >= 0
            """,
            name="ck_team_statistics_match_counts",
        ),
        db.CheckConstraint(
            """
            matches_played
            = matches_won
            + matches_lost
            + matches_tied
            + no_results
            """,
            name="ck_team_statistics_match_total",
        ),
        db.CheckConstraint(
            "win_percentage >= 0 AND win_percentage <= 100",
            name="ck_team_statistics_win_percentage",
        ),
        db.CheckConstraint(
            """
            tosses_won >= 0
            AND batting_first_wins >= 0
            AND chasing_wins >= 0
            """,
            name="ck_team_statistics_win_counts",
        ),
        db.CheckConstraint(
            """
            total_runs_scored >= 0
            AND total_runs_conceded >= 0
            AND wickets_lost >= 0
            AND wickets_taken >= 0
            AND highest_team_score >= 0
            """,
            name="ck_team_statistics_performance_counts",
        ),
        db.CheckConstraint(
            """
            lowest_completed_score IS NULL
            OR lowest_completed_score >= 0
            """,
            name="ck_team_statistics_lowest_score",
        ),
        db.CheckConstraint(
            """
            largest_win_by_runs >= 0
            AND largest_win_by_wickets >= 0
            AND largest_win_by_wickets <= 20
            """,
            name="ck_team_statistics_largest_wins",
        ),
        db.CheckConstraint(
            """
            current_winning_streak >= 0
            AND longest_winning_streak >= 0
            AND current_winning_streak <= longest_winning_streak
            """,
            name="ck_team_statistics_streaks",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<TeamStatistics team_id={self.team_id} "
            f"format_id={self.match_format_id} "
            f"matches={self.matches_played}>"
        )