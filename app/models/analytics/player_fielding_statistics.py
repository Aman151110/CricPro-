from app.extensions import db
from app.models.core import BaseModel


class PlayerFieldingStatistics(BaseModel):
    """
    Stores detailed career fielding statistics for a player and match format.
    """

    __tablename__ = "player_fielding_statistics"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_player_fielding_statistics_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_player_fielding_statistics_player_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    match_format_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "match_formats.id",
            name="fk_player_fielding_statistics_match_format_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    matches_played = db.Column(db.Integer, nullable=False, default=0)
    innings_fielded = db.Column(db.Integer, nullable=False, default=0)

    catches = db.Column(db.Integer, nullable=False, default=0)
    stumpings = db.Column(db.Integer, nullable=False, default=0)

    direct_run_outs = db.Column(db.Integer, nullable=False, default=0)
    assisted_run_outs = db.Column(db.Integer, nullable=False, default=0)

    missed_catches = db.Column(db.Integer, nullable=False, default=0)
    missed_stumpings = db.Column(db.Integer, nullable=False, default=0)

    total_dismissals = db.Column(db.Integer, nullable=False, default=0)

    fielding_points = db.Column(
        db.Numeric(12, 2),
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
            "player_fielding_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        backref=db.backref(
            "fielding_statistics_entries",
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
            "player_fielding_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "player_id",
            "match_format_id",
            name="uq_player_fielding_statistics_player_format",
        ),
        db.Index(
            "ix_player_fielding_statistics_user_player_format",
            "user_id",
            "player_id",
            "match_format_id",
        ),
        db.CheckConstraint(
            """
            matches_played >= 0
            AND innings_fielded >= 0
            """,
            name="ck_player_fielding_statistics_match_counts",
        ),
        db.CheckConstraint(
            """
            catches >= 0
            AND stumpings >= 0
            AND direct_run_outs >= 0
            AND assisted_run_outs >= 0
            AND missed_catches >= 0
            AND missed_stumpings >= 0
            AND total_dismissals >= 0
            """,
            name="ck_player_fielding_statistics_counts",
        ),
        db.CheckConstraint(
            """
            total_dismissals
            = catches
            + stumpings
            + direct_run_outs
            + assisted_run_outs
            """,
            name="ck_player_fielding_statistics_dismissals_consistent",
        ),
        db.CheckConstraint(
            "fielding_points >= 0",
            name="ck_player_fielding_statistics_points",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<PlayerFieldingStatistics "
            f"player_id={self.player_id} "
            f"format_id={self.match_format_id} "
            f"dismissals={self.total_dismissals}>"
        )