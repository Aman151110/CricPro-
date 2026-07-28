from app.extensions import db
from app.models.core import BaseModel


class GroundStatistics(BaseModel):
    """
    Stores aggregate match statistics for one ground and match format.
    """

    __tablename__ = "ground_statistics"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_ground_statistics_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    ground_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "grounds.id",
            name="fk_ground_statistics_ground_id",
            ondelete="CASCADE",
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

    matches_played = db.Column(db.Integer, nullable=False, default=0)

    batting_first_wins = db.Column(db.Integer, nullable=False, default=0)
    chasing_wins = db.Column(db.Integer, nullable=False, default=0)
    tied_matches = db.Column(db.Integer, nullable=False, default=0)
    no_results = db.Column(db.Integer, nullable=False, default=0)

    toss_winner_match_wins = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    toss_batting_decisions = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    toss_bowling_decisions = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_runs = db.Column(db.Integer, nullable=False, default=0)
    total_wickets = db.Column(db.Integer, nullable=False, default=0)
    total_legal_balls = db.Column(db.Integer, nullable=False, default=0)

    average_first_innings_score = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    average_second_innings_score = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    highest_team_score = db.Column(db.Integer, nullable=False, default=0)

    lowest_completed_score = db.Column(
        db.Integer,
        nullable=True,
    )

    highest_successful_chase = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    lowest_defended_score = db.Column(
        db.Integer,
        nullable=True,
    )

    average_runs_per_wicket = db.Column(
        db.Numeric(10, 2),
        nullable=True,
    )

    average_runs_per_over = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    last_recalculated_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        backref=db.backref(
            "ground_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    ground = db.relationship(
        "Ground",
        foreign_keys=[ground_id],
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
            "ground_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "ground_id",
            "match_format_id",
            name="uq_ground_statistics_ground_format",
        ),
        db.CheckConstraint(
            """
            matches_played >= 0
            AND batting_first_wins >= 0
            AND chasing_wins >= 0
            AND tied_matches >= 0
            AND no_results >= 0
            """,
            name="ck_ground_statistics_match_counts",
        ),
        db.CheckConstraint(
            """
            matches_played
            = batting_first_wins
            + chasing_wins
            + tied_matches
            + no_results
            """,
            name="ck_ground_statistics_match_total",
        ),
        db.CheckConstraint(
            """
            toss_winner_match_wins >= 0
            AND toss_batting_decisions >= 0
            AND toss_bowling_decisions >= 0
            """,
            name="ck_ground_statistics_toss_counts",
        ),
        db.CheckConstraint(
            """
            total_runs >= 0
            AND total_wickets >= 0
            AND total_legal_balls >= 0
            """,
            name="ck_ground_statistics_totals",
        ),
        db.CheckConstraint(
            """
            average_first_innings_score >= 0
            AND average_second_innings_score >= 0
            AND highest_team_score >= 0
            AND highest_successful_chase >= 0
            """,
            name="ck_ground_statistics_score_values",
        ),
        db.CheckConstraint(
            """
            lowest_completed_score IS NULL
            OR lowest_completed_score >= 0
            """,
            name="ck_ground_statistics_lowest_score",
        ),
        db.CheckConstraint(
            """
            lowest_defended_score IS NULL
            OR lowest_defended_score >= 0
            """,
            name="ck_ground_statistics_lowest_defended",
        ),
        db.CheckConstraint(
            """
            average_runs_per_wicket IS NULL
            OR average_runs_per_wicket >= 0
            """,
            name="ck_ground_statistics_runs_per_wicket",
        ),
        db.CheckConstraint(
            "average_runs_per_over >= 0",
            name="ck_ground_statistics_runs_per_over",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<GroundStatistics ground_id={self.ground_id} "
            f"format_id={self.match_format_id} "
            f"matches={self.matches_played}>"
        )