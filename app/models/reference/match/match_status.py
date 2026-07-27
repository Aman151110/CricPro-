from app.extensions import db
from app.models.reference import ReferenceBase


class MatchStatus(ReferenceBase):
    __tablename__ = "match_statuses"

    matches = db.relationship(
        "CricketMatch",
        back_populates="match_status",
        lazy="selectin",
    )