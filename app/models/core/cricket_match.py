from app.extensions import db
from app.models.core import BaseModel


class CricketMatch(BaseModel):

    __tablename__ = "matches"

    tournament_id = db.Column(
        db.Integer,
        db.ForeignKey("tournaments.id")
    )

    ground_id = db.Column(
        db.Integer,
        db.ForeignKey("grounds.id")
    )

    team1_id = db.Column(
        db.Integer,
        db.ForeignKey("teams.id"),
        nullable=False
    )

    team2_id = db.Column(
        db.Integer,
        db.ForeignKey("teams.id"),
        nullable=False
    )

    match_type = db.Column(db.String(30))

    match_number = db.Column(db.String(30))

    scheduled_at = db.Column(db.DateTime)

    toss_winner_id = db.Column(
        db.Integer,
        db.ForeignKey("teams.id")
    )

    toss_decision = db.Column(db.String(20))

    winner_id = db.Column(
        db.Integer,
        db.ForeignKey("teams.id")
    )

    victory_margin = db.Column(db.String(100))

    status = db.Column(db.String(20))

    result = db.Column(db.Text)

    weather = db.Column(db.String(120))

    temperature = db.Column(db.Float)

    humidity = db.Column(db.Integer)