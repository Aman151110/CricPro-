from app.extensions import db
from app.models.reference import ReferenceBase


class TournamentStatus(ReferenceBase):
    __tablename__ = "tournament_statuses"

    tournament_editions = db.relationship(
        "TournamentEdition",
        back_populates="tournament_status",
        lazy="selectin",
    )