from app.extensions import db
from app.models.core import BaseModel


class TournamentTeam(BaseModel):

    __tablename__ = "tournament_teams"

    tournament_id = db.Column(
        db.Integer,
        db.ForeignKey("tournaments.id"),
        nullable=False
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey("teams.id"),
        nullable=False
    )