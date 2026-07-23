from app.extensions import db
from app.models.core import BaseModel


class PlayingXI(BaseModel):

    __tablename__ = "playing_xi"

    match_id = db.Column(
        db.Integer,
        db.ForeignKey("matches.id")
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey("players.id")
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey("teams.id")
    )

    batting_position = db.Column(
        db.Integer
    )

    is_captain = db.Column(
        db.Boolean,
        default=False
    )

    is_wicket_keeper = db.Column(
        db.Boolean,
        default=False
    )

    is_impact_player = db.Column(
        db.Boolean,
        default=False
    )