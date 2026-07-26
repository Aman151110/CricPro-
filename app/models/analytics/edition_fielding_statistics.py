from app.extensions import db
from app.models.core import BaseModel


class EditionFieldingStatistics(BaseModel):
    """
    Stores a player's aggregated fielding statistics for one
    TournamentEdition.

    These values are derived from FieldingInnings and BallEvent.
    """

    __tablename__ = "edition_fielding_statistics"

    tournament_edition_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "tournament_editions.id",
        name="fk_edition_fielding_statistics_tournament_edition_id",
        ondelete="CASCADE",
    ),
    nullable=False,
    index=True,
)

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_edition_fielding_statistics_player_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_edition_fielding_statistics_team_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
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
            "tournament_edition_id",
            "player_id",
            name="uq_edition_fielding_player",
        ),
        db.CheckConstraint(
            "matches >= 0",
            name="ck_edition_fielding_matches_non_negative",
        ),
        db.CheckConstraint(
            "innings >= 0",
            name="ck_edition_fielding_innings_non_negative",
        ),
        db.CheckConstraint(
            "catches >= 0",
            name="ck_edition_fielding_catches_non_negative",
        ),
        db.CheckConstraint(
            "stumpings >= 0",
            name="ck_edition_fielding_stumpings_non_negative",
        ),
        db.CheckConstraint(
            "direct_run_outs >= 0",
            name="ck_edition_fielding_direct_run_outs_non_negative",
        ),
        db.CheckConstraint(
            "assisted_run_outs >= 0",
            name="ck_edition_fielding_assisted_run_outs_non_negative",
        ),
        db.CheckConstraint(
            "catches_dropped >= 0",
            name="ck_edition_fielding_dropped_catches_non_negative",
        ),
        db.CheckConstraint(
            "stumpings_missed >= 0",
            name="ck_edition_fielding_missed_stumpings_non_negative",
        ),
        db.CheckConstraint(
            "run_out_chances_missed >= 0",
            name="ck_edition_fielding_missed_run_outs_non_negative",
        ),
        db.CheckConstraint(
            "substitute_catches >= 0",
            name="ck_edition_fielding_sub_catches_non_negative",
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
            f"<EditionFieldingStatistics "
            f"edition_id={self.tournament_edition_id} "
            f"player_id={self.player_id} "
            f"dismissals={self.total_dismissal_contributions}>"
        )