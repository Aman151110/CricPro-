from app.extensions import db
from app.models.reference import ReferenceBase


class ExtraType(ReferenceBase):
    """
    Reference values for cricket extras.

    Examples:
        Wide
        No Ball
        Bye
        Leg Bye
        Penalty
    """

    __tablename__ = "extra_types"

    ball_events = db.relationship(
        "BallEvent",
        foreign_keys="BallEvent.extra_type_id",
        back_populates="extra_type",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return (
            f"<ExtraType id={self.id} "
            f"code='{self.code}' "
            f"name='{self.name}'>"
        )