from app.extensions import db
from app.models.reference import ReferenceBase


class TournamentType(ReferenceBase):
    __tablename__ = "tournament_types"

    tournaments = db.relationship(
        "Tournament",
        back_populates="tournament_type",
        lazy="selectin",
    )