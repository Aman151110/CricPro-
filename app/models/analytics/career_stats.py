from app.extensions import db
from app.models.core import BaseModel


class CareerStats(BaseModel):
    """
    Stores a compact career summary for one player and match format.

    Detailed batting, bowling and fielding totals are stored in their
    dedicated analytics tables.
    """

    __tablename__ = "career_stats"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_career_stats_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_career_stats_player_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    match_format_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "match_formats.id",
            name="fk_career_stats_match_format_id",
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

    player_of_match_awards = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    batting_innings = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    highest_score = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    batting_average = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    batting_strike_rate = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    bowling_innings = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_wickets = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    best_bowling_wickets = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    best_bowling_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    bowling_average = db.Column(
        db.Numeric(10, 2),
        nullable=True,
    )

    bowling_economy = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    total_catches = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_stumpings = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_run_outs = db.Column(
        db.Integer,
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
            "career_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        backref=db.backref(
            "career_statistics_entries",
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
            "career_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "player_id",
            "match_format_id",
            name="uq_career_stats_player_format",
        ),
        db.Index(
            "ix_career_stats_user_player_format",
            "user_id",
            "player_id",
            "match_format_id",
        ),
        db.CheckConstraint(
            "matches_played >= 0",
            name="ck_career_stats_matches_non_negative",
        ),
        db.CheckConstraint(
            "matches_won >= 0 AND matches_won <= matches_played",
            name="ck_career_stats_matches_won_valid",
        ),
        db.CheckConstraint(
            """
            player_of_match_awards >= 0
            AND batting_innings >= 0
            AND total_runs >= 0
            AND highest_score >= 0
            """,
            name="ck_career_stats_batting_counts_non_negative",
        ),
        db.CheckConstraint(
            """
            batting_average >= 0
            AND batting_strike_rate >= 0
            """,
            name="ck_career_stats_batting_rates_non_negative",
        ),
        db.CheckConstraint(
            """
            bowling_innings >= 0
            AND total_wickets >= 0
            AND best_bowling_wickets >= 0
            AND best_bowling_runs >= 0
            """,
            name="ck_career_stats_bowling_counts_non_negative",
        ),
        db.CheckConstraint(
            "bowling_average IS NULL OR bowling_average >= 0",
            name="ck_career_stats_bowling_average_non_negative",
        ),
        db.CheckConstraint(
            "bowling_economy >= 0",
            name="ck_career_stats_bowling_economy_non_negative",
        ),
        db.CheckConstraint(
            """
            total_catches >= 0
            AND total_stumpings >= 0
            AND total_run_outs >= 0
            """,
            name="ck_career_stats_fielding_non_negative",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<CareerStats player_id={self.player_id} "
            f"format_id={self.match_format_id} "
            f"matches={self.matches_played}>"
        )