from app.extensions import db
from app.models.core import BaseModel


class BattingInnings(BaseModel):
    """
    Stores one player's batting performance in a match innings.

    This record will ultimately be calculated and updated from BallEvent.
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

    batting_position = db.Column(
        db.SmallInteger,
        nullable=True,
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

    dot_balls = db.Column(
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

    minutes_batted = db.Column(
        db.Integer,
        nullable=True,
    )

    dismissal_type_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "dismissal_types.id",
        name="fk_batting_innings_dismissal_type_id",
        ondelete="RESTRICT",
    ),
    nullable=True,
    index=True,
)

    dismissed_by_bowler_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "players.id",
        name="fk_batting_innings_dismissed_by_bowler_id",
        ondelete="RESTRICT",
    ),
    nullable=True,
    index=True,
)


    fielder_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "players.id",
        name="fk_batting_innings_fielder_id",
        ondelete="RESTRICT",
    ),
    nullable=True,
    index=True,
)

    dismissal_text = db.Column(
        db.String(255),
        nullable=True,
    )

    is_out = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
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

    is_substitute = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_finalized = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    entry_ball_sequence = db.Column(
        db.Integer,
        nullable=True,
    )

    dismissal_ball_sequence = db.Column(
        db.Integer,
        nullable=True,
    )

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="batting_scorecards",
        lazy="selectin",
)

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "player_id",
            name="uq_batting_innings_player",
        ),
        db.CheckConstraint(
            "batting_position IS NULL OR batting_position > 0",
            name="ck_batting_position_positive",
        ),
        db.CheckConstraint(
            "runs >= 0",
            name="ck_batting_runs_non_negative",
        ),
        db.CheckConstraint(
            "balls_faced >= 0",
            name="ck_batting_balls_non_negative",
        ),
        db.CheckConstraint(
            "dot_balls >= 0",
            name="ck_batting_dot_balls_non_negative",
        ),
        db.CheckConstraint(
            "fours >= 0",
            name="ck_batting_fours_non_negative",
        ),
        db.CheckConstraint(
            "sixes >= 0",
            name="ck_batting_sixes_non_negative",
        ),
        db.CheckConstraint(
            "minutes_batted IS NULL OR minutes_batted >= 0",
            name="ck_batting_minutes_non_negative",
        ),
    )

    @property
    def strike_rate(self) -> float:
        if self.balls_faced == 0:
            return 0.0

        return round((self.runs / self.balls_faced) * 100, 2)

    @property
    def is_not_out(self) -> bool:
        return not self.is_out and not self.is_retired_out

    def __repr__(self) -> str:
        return (
            f"<BattingInnings player_id={self.player_id} "
            f"runs={self.runs} balls={self.balls_faced}>"
        )