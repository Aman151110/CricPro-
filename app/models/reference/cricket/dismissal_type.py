from app.extensions import db
from app.models.reference import ReferenceBase


class DismissalType(ReferenceBase):
    """
    Reference values for cricket dismissal types.

    Examples:
        Bowled
        Caught
        LBW
        Run Out
        Stumped
        Hit Wicket
        Retired Out
    """

    __tablename__ = "dismissal_types"

    batting_dismissals = db.relationship(
        "BattingInnings",
        foreign_keys="BattingInnings.dismissal_type_id",
        back_populates="dismissal_type",
        lazy="selectin",
    )

    fall_of_wickets = db.relationship(
        "FallOfWicket",
        foreign_keys="FallOfWicket.dismissal_type_id",
        back_populates="dismissal_type",
        lazy="selectin",
    )

    ball_events = db.relationship(
        "BallEvent",
        foreign_keys="BallEvent.dismissal_type_id",
        back_populates="dismissal_type",
        lazy="selectin",
    )

    def __repr__(self) -> str:
        return (
            f"<DismissalType id={self.id} "
            f"code='{self.code}' "
            f"name='{self.name}'>"
        )