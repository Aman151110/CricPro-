from app.extensions import db
from app.models.base import BaseModel


class Team(BaseModel):

    __tablename__ = "teams"

    name = db.Column(
        db.String(120),
        nullable=False
    )

    short_name = db.Column(
        db.String(10)
    )

    logo = db.Column(
        db.String(255)
    )

    primary_color = db.Column(
        db.String(20)
    )

    secondary_color = db.Column(
        db.String(20)
    )