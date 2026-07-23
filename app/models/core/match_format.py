from app.extensions import db
from app.models.core import BaseModel


class MatchFormat(BaseModel):

    __tablename__ = "match_formats"

    name = db.Column(
        db.String(50),
        nullable=False,
        unique=True
    )

    short_name = db.Column(
        db.String(20),
        unique=True
    )

    description = db.Column(
        db.Text
    )

    overs_per_innings = db.Column(
        db.Integer
    )

    innings_count = db.Column(
        db.Integer,
        default=2
    )

    players_per_team = db.Column(
        db.Integer,
        default=11
    )

    minimum_players = db.Column(
        db.Integer,
        default=11
    )

    balls_per_over = db.Column(
        db.Integer,
        default=6
    )

    super_over_enabled = db.Column(
        db.Boolean,
        default=False
    )

    powerplay_enabled = db.Column(
        db.Boolean,
        default=True
    )

    follow_on_enabled = db.Column(
        db.Boolean,
        default=False
    )

    declaration_allowed = db.Column(
        db.Boolean,
        default=False
    )

    is_custom = db.Column(
        db.Boolean,
        default=False
    )