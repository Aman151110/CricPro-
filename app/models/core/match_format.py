from app.extensions import db
from .base import BaseModel


class MatchFormat(BaseModel):
    """
    Defines configurable match rules.

    Supports standard formats and custom formats such as:
        5-over
        7-over
        13-over
        35-over
    """

    __tablename__ = "match_formats"

    created_by_user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_match_formats_created_by_user_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    code = db.Column(
        db.String(50),
        nullable=False,
        unique=True,
        index=True,
    )

    name = db.Column(
        db.String(100),
        nullable=False,
        unique=True,
        index=True,
    )

    short_name = db.Column(
        db.String(30),
        nullable=False,
    )

    description = db.Column(
        db.Text,
        nullable=True,
    )

    overs_per_innings = db.Column(
        db.Integer,
        nullable=True,
    )

    innings_count = db.Column(
        db.SmallInteger,
        nullable=False,
        default=1,
    )

    players_per_team = db.Column(
        db.SmallInteger,
        nullable=False,
        default=11,
    )

    minimum_players = db.Column(
        db.SmallInteger,
        nullable=False,
        default=3,
    )

    balls_per_over = db.Column(
        db.SmallInteger,
        nullable=False,
        default=6,
    )

    maximum_overs_per_bowler = db.Column(
        db.Integer,
        nullable=True,
    )

    super_over_enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    powerplay_enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    follow_on_enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    declaration_allowed = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_custom = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    created_by_user = db.relationship(
        "User",
        foreign_keys=[created_by_user_id],
        back_populates="created_match_formats",
        lazy="selectin",
    )

    tournament_editions = db.relationship(
        "TournamentEdition",
        back_populates="match_format",
        lazy="selectin",
    )

    matches = db.relationship(
        "CricketMatch",
        back_populates="match_format",
        lazy="selectin",
    )

    __table_args__ = (
        db.CheckConstraint(
            "overs_per_innings IS NULL OR overs_per_innings > 0",
            name="ck_match_formats_overs_positive",
        ),
        db.CheckConstraint(
            "innings_count > 0",
            name="ck_match_formats_innings_count_positive",
        ),
        db.CheckConstraint(
            "minimum_players >= 3",
            name="ck_match_formats_minimum_players",
        ),
        db.CheckConstraint(
            "players_per_team >= minimum_players",
            name="ck_match_formats_valid_player_count",
        ),
        db.CheckConstraint(
            "balls_per_over > 0",
            name="ck_match_formats_balls_per_over_positive",
        ),
        db.CheckConstraint(
            """
            maximum_overs_per_bowler IS NULL
            OR maximum_overs_per_bowler > 0
            """,
            name="ck_match_formats_bowler_overs_positive",
        ),
        db.CheckConstraint(
            """
            overs_per_innings IS NULL
            OR maximum_overs_per_bowler IS NULL
            OR maximum_overs_per_bowler <= overs_per_innings
            """,
            name="ck_match_formats_bowler_overs_within_innings",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<MatchFormat id={self.id} "
            f"code='{self.code}' name='{self.name}'>"
        )