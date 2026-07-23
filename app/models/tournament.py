from app.extensions import db
from app.models.base import BaseModel


class Tournament(BaseModel):

    __tablename__ = "tournaments"

    name = db.Column(db.String(120), nullable=False)

    season = db.Column(db.String(20))

    format = db.Column(db.String(20))

    overs = db.Column(db.Integer)

    organizer = db.Column(db.String(100))

    logo = db.Column(db.String(255))

    start_date = db.Column(db.Date)

    end_date = db.Column(db.Date)

    prize_money = db.Column(db.Float)

    winner = db.Column(db.String(100))

    runner_up = db.Column(db.String(100))

    status = db.Column(db.String(30))