from app.extensions import db
from app.models.reference import ReferenceBase


class PitchType(ReferenceBase):
    __tablename__ = "pitch_types"

    grounds = db.relationship(
        "Ground",
        back_populates="pitch_type",
        lazy="selectin",
    )