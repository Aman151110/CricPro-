from app.extensions import db
from app.models.reference import ReferenceBase


class PlayerStatus(ReferenceBase):
    __tablename__ = "player_statuses"

    players = db.relationship(
        "Player",
        back_populates="player_status",
        lazy="selectin",
    )