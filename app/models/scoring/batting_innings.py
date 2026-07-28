from app.extensions import db
from app.models.core import BaseModel


class BattingInnings(BaseModel):
    """
    Stores one batter's scorecard entry for a particular innings.
    """

    __tablename__ = "batting_innings"

    innings_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "innings.id",
            name="fk_batting_innings_innings_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_batting_innings_player_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    dismissal_type_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "dismissal_types.id",
            name="fk_batting_innings_dismissal_type_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    dismissed_by_bowler_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_batting_innings_dismissed_by_bowler_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    fielder_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_batting_innings_fielder_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    batting_position = db.Column(
        db.SmallInteger,
        nullable=False,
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

    dot_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    strike_rate = db.Column(
        db.Numeric(8, 2),
        nullable=False,
        default=0,
    )

    is_out = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    is_retired_hurt = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_retired_out = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    dismissal_text = db.Column(
        db.String(255),
        nullable=True,
    )

    started_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    completed_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="batting_scorecards",
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        back_populates="batting_scorecard_entries",
        lazy="selectin",
    )

    dismissal_type = db.relationship(
        "DismissalType",
        foreign_keys=[dismissal_type_id],
        back_populates="batting_dismissals",
        lazy="selectin",
    )

    dismissed_by_bowler = db.relationship(
        "Player",
        foreign_keys=[dismissed_by_bowler_id],
        back_populates="wickets_as_dismissing_bowler",
        lazy="selectin",
    )

    fielder = db.relationship(
        "Player",
        foreign_keys=[fielder_id],
        back_populates="dismissals_as_fielder",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "player_id",
            name="uq_batting_innings_innings_player",
        ),
        db.UniqueConstraint(
            "innings_id",
            "batting_position",
            name="uq_batting_innings_position",
        ),
        db.CheckConstraint(
            "batting_position > 0",
            name="ck_batting_innings_position_positive",
        ),
        db.CheckConstraint(
            "runs >= 0",
            name="ck_batting_innings_runs_non_negative",
        ),
        db.CheckConstraint(
            "balls_faced >= 0",
            name="ck_batting_innings_balls_non_negative",
        ),
        db.CheckConstraint(
            "fours >= 0",
            name="ck_batting_innings_fours_non_negative",
        ),
        db.CheckConstraint(
            "sixes >= 0",
            name="ck_batting_innings_sixes_non_negative",
        ),
        db.CheckConstraint(
            "dot_balls >= 0",
            name="ck_batting_innings_dots_non_negative",
        ),
        db.CheckConstraint(
            "dot_balls <= balls_faced",
            name="ck_batting_innings_dots_not_above_balls",
        ),
        db.CheckConstraint(
            "strike_rate >= 0",
            name="ck_batting_innings_strike_rate_non_negative",
        ),
        db.CheckConstraint(
            """
            fours * 4 + sixes * 6 <= runs
            """,
            name="ck_batting_innings_boundaries_consistent",
        ),
        db.CheckConstraint(
            """
            NOT (
                is_retired_hurt = 1
                AND is_retired_out = 1
            )
            """,
            name="ck_batting_innings_retirement_status",
        ),
        db.CheckConstraint(
            """
            dismissed_by_bowler_id IS NULL
            OR dismissed_by_bowler_id != player_id
            """,
            name="ck_batting_innings_bowler_different_player",
        ),
        db.CheckConstraint(
            """
            fielder_id IS NULL
            OR fielder_id != player_id
            """,
            name="ck_batting_innings_fielder_different_player",
        ),
        db.CheckConstraint(
            """
            started_at IS NULL
            OR completed_at IS NULL
            OR completed_at >= started_at
            """,
            name="ck_batting_innings_valid_times",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<BattingInnings innings_id={self.innings_id} "
            f"player_id={self.player_id} "
            f"runs={self.runs} "
            f"balls={self.balls_faced}>"
        )