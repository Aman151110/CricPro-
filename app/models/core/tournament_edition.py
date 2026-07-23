from app.extensions import db
from app.models.core import BaseModel


class TournamentEdition(BaseModel):

    __tablename__ = "tournament_editions"

    tournament_id = db.Column(
        db.Integer,
        db.ForeignKey("tournaments.id"),
        nullable=False
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    season_year = db.Column(
        db.Integer,
        nullable=False
    )

    edition_number = db.Column(
        db.Integer
    )

    start_date = db.Column(
        db.Date
    )

    end_date = db.Column(
        db.Date
    )

    host_country = db.Column(
        db.String(100)
    )

    description = db.Column(
        db.Text
    )

    is_active = db.Column(
        db.Boolean,
        default=False
    )