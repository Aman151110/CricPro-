from app.extensions import db
from app.models.reference import ReferenceBase


class PlayerType(ReferenceBase):
    __tablename__ = "player_types"

    players = db.relationship(
        "Player",
        back_populates="player_type",
        lazy="selectin",
    )