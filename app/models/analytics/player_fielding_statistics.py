from app.extensions import db
from app.models.core import BaseModel


class PlayerFieldingStatistics(BaseModel):
    """
    Stores aggregated fielding statistics for a player in one match format.

    These values are derived from FieldingInnings and wicket events.
    """

    __tablename__ = "player_fielding_statistics"

    player_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "players.id",
        name="fk_player_fielding_statistics_player_id",
        ondelete="RESTRICT",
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

    matches = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    innings = db.Column(
        db.Integer,
        nullable=False,
        default=0,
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

    substitute_catches = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    __table_args__ = (
        db.UniqueConstraint(
            "player_id",
            "match_format_id",
            name="uq_player_fielding_statistics_format",
        ),
        db.CheckConstraint(
            "matches >= 0",
            name="ck_player_fielding_matches_non_negative",
        ),
        db.CheckConstraint(
            "innings >= 0",
            name="ck_player_fielding_innings_non_negative",
        ),
        db.CheckConstraint(
            "catches >= 0",
            name="ck_player_fielding_catches_non_negative",
        ),
        db.CheckConstraint(
            "stumpings >= 0",
            name="ck_player_fielding_stumpings_non_negative",
        ),
        db.CheckConstraint(
            "direct_run_outs >= 0",
            name="ck_player_fielding_direct_run_outs_non_negative",
        ),
        db.CheckConstraint(
            "assisted_run_outs >= 0",
            name="ck_player_fielding_assisted_run_outs_non_negative",
        ),
        db.CheckConstraint(
            "catches_dropped >= 0",
            name="ck_player_fielding_dropped_catches_non_negative",
        ),
        db.CheckConstraint(
            "stumpings_missed >= 0",
            name="ck_player_fielding_missed_stumpings_non_negative",
        ),
        db.CheckConstraint(
            "run_out_chances_missed >= 0",
            name="ck_player_fielding_missed_run_outs_non_negative",
        ),
        db.CheckConstraint(
            "substitute_catches >= 0",
            name="ck_player_fielding_substitute_catches_non_negative",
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
            f"<PlayerFieldingStatistics player_id={self.player_id} "
            f"format_id={self.match_format_id} "
            f"dismissals={self.total_dismissal_contributions}>"
        )