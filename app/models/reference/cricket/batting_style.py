from app.extensions import db
from app.models.reference import ReferenceBase


class BattingStyle(ReferenceBase):
    __tablename__ = "batting_styles"

    players = db.relationship(
        "Player",
        back_populates="batting_style",
        lazy="selectin",
    )