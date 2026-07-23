from app.extensions import db
from app.models.base import BaseModel


class Player(BaseModel):

    __tablename__ = "players"

    first_name = db.Column(db.String(80))

    last_name = db.Column(db.String(80))

    full_name = db.Column(db.String(150))

    photo = db.Column(db.String(255))

    dob = db.Column(db.Date)

    batting_style = db.Column(db.String(50))

    bowling_style = db.Column(db.String(50))

    bowling_type = db.Column(db.String(50))

    role = db.Column(db.String(50))

    jersey_number = db.Column(db.Integer)

    phone = db.Column(db.String(20))

    email = db.Column(db.String(120))

    city = db.Column(db.String(80))

    state = db.Column(db.String(80))

    country = db.Column(db.String(80))

    height = db.Column(db.Float)

    weight = db.Column(db.Float)

    active = db.Column(
        db.Boolean,
        default=True
    )