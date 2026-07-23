from app.extensions import db
from app.models.base import BaseModel


class Ground(BaseModel):

    __tablename__ = "grounds"

    name = db.Column(db.String(120), nullable=False)

    city = db.Column(db.String(80))

    state = db.Column(db.String(80))

    country = db.Column(db.String(80))

    address = db.Column(db.String(250))

    latitude = db.Column(db.Float)

    longitude = db.Column(db.Float)

    capacity = db.Column(db.Integer)

    pitch_type = db.Column(db.String(50))

    boundary_length = db.Column(db.Integer)

    flood_lights = db.Column(db.Boolean, default=False)

    average_first_innings_score = db.Column(db.Integer)

    average_second_innings_score = db.Column(db.Integer)

    image = db.Column(db.String(255))