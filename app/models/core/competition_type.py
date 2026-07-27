from app.extensions import db
from .base import BaseModel


class CompetitionType(BaseModel):
    """
    Describes the level or environment of a cricket competition.

    Examples:
        International
        Domestic
        Club
        College
        School
        Corporate
        Friendly
        Street Cricket
        Box Cricket
    """

    __tablename__ = "competition_types"

    code = db.Column(
        db.String(30),
        nullable=False,
        unique=True,
        index=True,
    )

    name = db.Column(
        db.String(100),
        nullable=False,
        unique=True,
        index=True,
    )

    short_name = db.Column(
        db.String(30),
        nullable=True,
    )

    description = db.Column(
        db.Text,
        nullable=True,
    )

    display_order = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    tournaments = db.relationship(
        "Tournament",
        back_populates="competition_type",
        lazy="selectin",
    )

    __table_args__ = (
        db.CheckConstraint(
            "display_order >= 0",
            name="ck_competition_types_display_order_non_negative",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<CompetitionType id={self.id} "
            f"code='{self.code}' name='{self.name}'>"
        )