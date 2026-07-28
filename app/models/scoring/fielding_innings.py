from app.extensions import db
from app.models.core import BaseModel


class FieldingInnings(BaseModel):
    """
    Stores one player's fielding figures for a particular innings.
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
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    stumpings = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    direct_run_outs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    assisted_run_outs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    missed_catches = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    missed_stumpings = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    fielding_points = db.Column(
        db.Numeric(8, 2),
        nullable=False,
        default=0,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="fielding_scorecards",
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        back_populates="fielding_scorecard_entries",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "player_id",
            name="uq_fielding_innings_innings_player",
        ),
        db.CheckConstraint(
            "catches >= 0",
            name="ck_fielding_innings_catches_non_negative",
        ),
        db.CheckConstraint(
            "stumpings >= 0",
            name="ck_fielding_innings_stumpings_non_negative",
        ),
        db.CheckConstraint(
            "direct_run_outs >= 0",
            name="ck_fielding_innings_direct_run_outs_non_negative",
        ),
        db.CheckConstraint(
            "assisted_run_outs >= 0",
            name="ck_fielding_innings_assisted_run_outs_non_negative",
        ),
        db.CheckConstraint(
            "missed_catches >= 0",
            name="ck_fielding_innings_missed_catches_non_negative",
        ),
        db.CheckConstraint(
            "missed_stumpings >= 0",
            name="ck_fielding_innings_missed_stumpings_non_negative",
        ),
        db.CheckConstraint(
            "fielding_points >= 0",
            name="ck_fielding_innings_points_non_negative",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<FieldingInnings innings_id={self.innings_id} "
            f"player_id={self.player_id} "
            f"catches={self.catches} "
            f"stumpings={self.stumpings}>"
        )