from app.extensions import db
from app.models.core import BaseModel


class EditionFieldingStatistics(BaseModel):
    """
    Stores one player's fielding statistics for a TournamentEdition.
    """

    __tablename__ = "edition_fielding_statistics"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_edition_fielding_statistics_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    tournament_edition_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_editions.id",
            name="fk_edition_fielding_statistics_edition_id",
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
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_edition_fielding_statistics_team_id",
            ondelete="SET NULL",
        ),
        nullable=True,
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
            "edition_fielding_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    tournament_edition = db.relationship(
        "TournamentEdition",
        foreign_keys=[tournament_edition_id],
        backref=db.backref(
            "fielding_statistics_entries",
            lazy="selectin",
            cascade="all, delete-orphan",
            passive_deletes=True,
        ),
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        backref=db.backref(
            "edition_fielding_statistics_entries",
            lazy="selectin",
            cascade="all, delete-orphan",
            passive_deletes=True,
        ),
        lazy="selectin",
    )

    team = db.relationship(
        "Team",
        foreign_keys=[team_id],
        backref=db.backref(
            "edition_fielding_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_edition_id",
            "player_id",
            name="uq_edition_fielding_statistics_edition_player",
        ),
        db.CheckConstraint(
            """
            matches_played >= 0
            AND innings_fielded >= 0
            """,
            name="ck_edition_fielding_statistics_match_counts",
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
            name="ck_edition_fielding_statistics_counts",
        ),
        db.CheckConstraint(
            """
            total_dismissals
            = catches
            + stumpings
            + direct_run_outs
            + assisted_run_outs
            """,
            name="ck_edition_fielding_statistics_dismissals",
        ),
        db.CheckConstraint(
            "fielding_points >= 0",
            name="ck_edition_fielding_statistics_points",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<EditionFieldingStatistics "
            f"edition_id={self.tournament_edition_id} "
            f"player_id={self.player_id} "
            f"dismissals={self.total_dismissals}>"
        )