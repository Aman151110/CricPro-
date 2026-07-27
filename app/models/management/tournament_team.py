from app.extensions import db
from app.models.core import BaseModel


class TournamentTeam(BaseModel):
    """
    Registers a team in a particular TournamentEdition.
    """

    __tablename__ = "tournament_teams"

    tournament_edition_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_editions.id",
            name="fk_tournament_teams_tournament_edition_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_tournament_teams_team_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    seed_number = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    registration_status = db.Column(
        db.String(30),
        nullable=False,
        default="REGISTERED",
        index=True,
    )

    registered_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    approved_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    withdrawn_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    withdrawal_reason = db.Column(
        db.Text,
        nullable=True,
    )

    is_host_team = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_defending_champion = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    notes = db.Column(
        db.Text,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    tournament_edition = db.relationship(
        "TournamentEdition",
        foreign_keys=[tournament_edition_id],
        back_populates="registered_teams",
        lazy="selectin",
    )

    team = db.relationship(
        "Team",
        foreign_keys=[team_id],
        back_populates="tournament_registrations",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_edition_id",
            "team_id",
            name="uq_tournament_teams_edition_team",
        ),
        db.UniqueConstraint(
            "tournament_edition_id",
            "seed_number",
            name="uq_tournament_teams_edition_seed",
        ),
        db.CheckConstraint(
            "seed_number IS NULL OR seed_number > 0",
            name="ck_tournament_teams_seed_positive",
        ),
        db.CheckConstraint(
            """
            registration_status IN (
                'REGISTERED',
                'PENDING',
                'APPROVED',
                'REJECTED',
                'WITHDRAWN',
                'DISQUALIFIED'
            )
            """,
            name="ck_tournament_teams_valid_status",
        ),
        db.CheckConstraint(
            """
            registered_at IS NULL
            OR approved_at IS NULL
            OR approved_at >= registered_at
            """,
            name="ck_tournament_teams_valid_approval_time",
        ),
        db.CheckConstraint(
            """
            registered_at IS NULL
            OR withdrawn_at IS NULL
            OR withdrawn_at >= registered_at
            """,
            name="ck_tournament_teams_valid_withdrawal_time",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<TournamentTeam "
            f"edition_id={self.tournament_edition_id} "
            f"team_id={self.team_id} "
            f"status='{self.registration_status}'>"
        )