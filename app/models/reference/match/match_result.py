from app.extensions import db
from app.models.reference import ReferenceBase


class MatchResult(ReferenceBase):
    __tablename__ = "match_results"

    matches = db.relationship(
        "CricketMatch",
        back_populates="match_result",
        lazy="selectin",
    )