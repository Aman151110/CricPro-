from app.extensions import db
from app.models.reference import ReferenceBase


class TossDecision(ReferenceBase):
    __tablename__ = "toss_decisions"

    matches = db.relationship(
        "CricketMatch",
        back_populates="toss_decision",
        lazy="selectin",
    )