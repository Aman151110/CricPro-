from app.extensions import db
from app.models.core import BaseModel


class TournamentSquad(BaseModel):
    """
    Represents one team's registered squad for a TournamentEdition.

    TournamentSquad is edition-specific, while TeamPlayer represents
    the team's general roster.
    """

    __tablename__ = "tournament_squads"

    tournament_edition_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_editions.id",
            name="fk_tournament_squads_tournament_edition_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_tournament_squads_team_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    squad_name = db.Column(
        db.String(100),
        nullable=True,
    )

    minimum_players = db.Column(
        db.SmallInteger,
        nullable=False,
        default=3,
    )

    maximum_players = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    registration_deadline = db.Column(
        db.DateTime,
        nullable=True,
    )

    announced_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    finalized_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    is_finalized = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    tournament_edition = db.relationship(
        "TournamentEdition",
        foreign_keys=[tournament_edition_id],
        back_populates="tournament_squads",
        lazy="selectin",
    )

    team = db.relationship(
        "Team",
        foreign_keys=[team_id],
        back_populates="tournament_squads",
        lazy="selectin",
    )

    squad_players = db.relationship(
        "TournamentSquadPlayer",
        foreign_keys="TournamentSquadPlayer.tournament_squad_id",
        back_populates="tournament_squad",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_edition_id",
            "team_id",
            name="uq_tournament_squad_edition_team",
        ),
        db.CheckConstraint(
            "minimum_players >= 3",
            name="ck_tournament_squad_minimum_players",
        ),
        db.CheckConstraint(
            """
            maximum_players IS NULL
            OR maximum_players >= minimum_players
            """,
            name="ck_tournament_squad_valid_maximum",
        ),
        db.CheckConstraint(
            """
            announced_at IS NULL
            OR finalized_at IS NULL
            OR finalized_at >= announced_at
            """,
            name="ck_tournament_squad_valid_finalized_time",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<TournamentSquad "
            f"edition_id={self.tournament_edition_id} "
            f"team_id={self.team_id}>"
        )