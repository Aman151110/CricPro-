from app.extensions import db
from app.models.core import BaseModel


class PlayerBattingStatistics(BaseModel):
    """
    Stores detailed career batting statistics for a player and match format.
    """

    __tablename__ = "player_batting_statistics"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_player_batting_statistics_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_player_batting_statistics_player_id",
            ondelete="CASCADE",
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

    matches_played = db.Column(db.Integer, nullable=False, default=0)
    innings_played = db.Column(db.Integer, nullable=False, default=0)
    not_outs = db.Column(db.Integer, nullable=False, default=0)

    runs = db.Column(db.Integer, nullable=False, default=0)
    balls_faced = db.Column(db.Integer, nullable=False, default=0)
    highest_score = db.Column(db.Integer, nullable=False, default=0)

    batting_average = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    strike_rate = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    hundreds = db.Column(db.Integer, nullable=False, default=0)
    fifties = db.Column(db.Integer, nullable=False, default=0)
    thirties = db.Column(db.Integer, nullable=False, default=0)
    ducks = db.Column(db.Integer, nullable=False, default=0)

    fours = db.Column(db.Integer, nullable=False, default=0)
    sixes = db.Column(db.Integer, nullable=False, default=0)
    dot_balls = db.Column(db.Integer, nullable=False, default=0)

    player_of_match_awards = db.Column(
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
            "player_batting_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        backref=db.backref(
            "batting_statistics_entries",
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
            "player_batting_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "player_id",
            "match_format_id",
            name="uq_player_batting_statistics_player_format",
        ),
        db.Index(
            "ix_player_batting_statistics_user_player_format",
            "user_id",
            "player_id",
            "match_format_id",
        ),
        db.CheckConstraint(
            """
            matches_played >= 0
            AND innings_played >= 0
            AND innings_played <= matches_played * 4
            """,
            name="ck_player_batting_statistics_match_counts",
        ),
        db.CheckConstraint(
            "not_outs >= 0 AND not_outs <= innings_played",
            name="ck_player_batting_statistics_not_outs_valid",
        ),
        db.CheckConstraint(
            """
            runs >= 0
            AND balls_faced >= 0
            AND highest_score >= 0
            AND batting_average >= 0
            AND strike_rate >= 0
            """,
            name="ck_player_batting_statistics_values_non_negative",
        ),
        db.CheckConstraint(
            """
            hundreds >= 0
            AND fifties >= 0
            AND thirties >= 0
            AND ducks >= 0
            AND fours >= 0
            AND sixes >= 0
            AND dot_balls >= 0
            AND player_of_match_awards >= 0
            """,
            name="ck_player_batting_statistics_counts_non_negative",
        ),
        db.CheckConstraint(
            "dot_balls <= balls_faced",
            name="ck_player_batting_statistics_dots_valid",
        ),
        db.CheckConstraint(
            "fours * 4 + sixes * 6 <= runs",
            name="ck_player_batting_statistics_boundaries_valid",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<PlayerBattingStatistics "
            f"player_id={self.player_id} "
            f"format_id={self.match_format_id} "
            f"runs={self.runs}>"
        )