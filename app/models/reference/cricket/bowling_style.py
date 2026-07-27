from app.extensions import db
from app.models.reference import ReferenceBase


class BowlingStyle(ReferenceBase):
    __tablename__ = "bowling_styles"

    players = db.relationship(
        "Player",
        back_populates="bowling_style",
        lazy="selectin",
    )