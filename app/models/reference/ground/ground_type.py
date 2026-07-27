from app.extensions import db
from app.models.reference import ReferenceBase


class GroundType(ReferenceBase):
    __tablename__ = "ground_types"

    grounds = db.relationship(
        "Ground",
        back_populates="ground_type",
        lazy="selectin",
    )