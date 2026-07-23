from app.extensions import db
from app.models.base import BaseModel


class TeamPlayer(BaseModel):

    __tablename__ = "team_players"

    team_id = db.Column(
        db.Integer,
        db.ForeignKey("teams.id"),
        nullable=False
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey("players.id"),
        nullable=False
    )

    jersey_number = db.Column(db.Integer)

    joined_on = db.Column(db.Date)

    left_on = db.Column(db.Date)

    is_current = db.Column(
        db.Boolean,
        default=True
    )