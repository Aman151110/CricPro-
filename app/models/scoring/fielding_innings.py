from app.extensions import db
from app.models.core import BaseModel


class FieldingInnings(BaseModel):
    """
    Stores one player's fielding performance in a match innings.
    """

    __tablename__ = "fielding_innings"

    innings_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "innings.id",
        name="fk_fielding_innings_innings_id",
        ondelete="CASCADE",
    ),
    nullable=False,
    index=True,
)

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_fielding_innings_player_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    catches = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    stumpings = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    direct_run_outs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    assisted_run_outs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    catches_dropped = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    stumpings_missed = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    run_out_chances_missed = db.Column(
        db.Integer,
        nullable=False,
        default=0,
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

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="fielding_scorecards",
        lazy="selectin",
)

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "player_id",
            name="uq_fielding_innings_player",
        ),
        db.CheckConstraint(
            "catches >= 0",
            name="ck_fielding_catches_non_negative",
        ),
        db.CheckConstraint(
            "stumpings >= 0",
            name="ck_fielding_stumpings_non_negative",
        ),
        db.CheckConstraint(
            "direct_run_outs >= 0",
            name="ck_fielding_direct_run_outs_non_negative",
        ),
        db.CheckConstraint(
            "assisted_run_outs >= 0",
            name="ck_fielding_assisted_run_outs_non_negative",
        ),
        db.CheckConstraint(
            "catches_dropped >= 0",
            name="ck_fielding_dropped_catches_non_negative",
        ),
        db.CheckConstraint(
            "stumpings_missed >= 0",
            name="ck_fielding_missed_stumpings_non_negative",
        ),
        db.CheckConstraint(
            "run_out_chances_missed >= 0",
            name="ck_fielding_missed_run_outs_non_negative",
        ),
    )

    @property
    def total_run_outs(self) -> int:
        return self.direct_run_outs + self.assisted_run_outs

    @property
    def total_dismissal_contributions(self) -> int:
        return self.catches + self.stumpings + self.total_run_outs

    def __repr__(self) -> str:
        return (
            f"<FieldingInnings player_id={self.player_id} "
            f"dismissals={self.total_dismissal_contributions}>"
        )