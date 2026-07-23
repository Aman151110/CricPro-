from app.extensions import db
from app.models.core import BaseModel


class MatchOfficial(BaseModel):

    __tablename__ = "match_officials"

    match_id = db.Column(
        db.Integer,
        db.ForeignKey("matches.id")
    )

    official_name = db.Column(
        db.String(100)
    )

    role = db.Column(
        db.String(50)
    )