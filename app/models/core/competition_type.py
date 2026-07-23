from app.extensions import db
from app.models.core import BaseModel


class CompetitionType(BaseModel):

    __tablename__ = "competition_types"

    name = db.Column(
        db.String(50),
        nullable=False,
        unique=True
    )

    description = db.Column(
        db.Text
    )

    is_official = db.Column(
        db.Boolean,
        default=True
    )