from app.extensions import db
from .base import BaseModel


class Tournament(BaseModel):
    """
    Represents a recurring tournament identity.

    Example:
        Tournament: Indian Premier League
        Edition: IPL 2026
    """

    __tablename__ = "tournaments"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_tournaments_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    competition_type_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "competition_types.id",
            name="fk_tournaments_competition_type_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    tournament_type_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_types.id",
            name="fk_tournaments_tournament_type_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    name = db.Column(
        db.String(150),
        nullable=False,
        index=True,
    )

    short_name = db.Column(
        db.String(50),
        nullable=False,
    )

    description = db.Column(
        db.Text,
        nullable=True,
    )

    organizer_name = db.Column(
        db.String(150),
        nullable=True,
    )

    logo_url = db.Column(
        db.String(500),
        nullable=True,
    )

    website_url = db.Column(
        db.String(500),
        nullable=True,
    )

    country = db.Column(
        db.String(100),
        nullable=True,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    user = db.relationship(
        "User",
        back_populates="tournaments",
        lazy="selectin",
    )

    competition_type = db.relationship(
        "CompetitionType",
        back_populates="tournaments",
        lazy="selectin",
    )

    tournament_type = db.relationship(
        "TournamentType",
        back_populates="tournaments",
        lazy="selectin",
    )

    editions = db.relationship(
        "TournamentEdition",
        back_populates="tournament",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "name",
            name="uq_tournaments_user_name",
        ),
        db.UniqueConstraint(
            "user_id",
            "short_name",
            name="uq_tournaments_user_short_name",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Tournament id={self.id} "
            f"user_id={self.user_id} "
            f"name='{self.name}'>"
        )