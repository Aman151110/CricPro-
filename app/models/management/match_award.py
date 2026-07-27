from app.extensions import db
from app.models.core import BaseModel


class MatchAward(BaseModel):
    """
    Stores an award given after a match.

    Examples:
        Player of the Match
        Best Batter
        Best Bowler
        Best Fielder
    """

    __tablename__ = "match_awards"

    cricket_match_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "matches.id",
            name="fk_match_awards_cricket_match_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    award_code = db.Column(
        db.String(50),
        nullable=False,
    )

    award_name = db.Column(
        db.String(100),
        nullable=False,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_match_awards_player_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_match_awards_team_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    rank = db.Column(
        db.SmallInteger,
        nullable=False,
        default=1,
    )

    is_primary_award = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    description = db.Column(
        db.Text,
        nullable=True,
    )

    awarded_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    cricket_match = db.relationship(
        "CricketMatch",
        foreign_keys=[cricket_match_id],
        back_populates="awards",
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        back_populates="match_awards",
        lazy="selectin",
    )

    team = db.relationship(
        "Team",
        foreign_keys=[team_id],
        back_populates="match_awards",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "cricket_match_id",
            "award_code",
            "player_id",
            "team_id",
            name="uq_match_award_recipient",
        ),
        db.CheckConstraint(
            "player_id IS NOT NULL OR team_id IS NOT NULL",
            name="ck_match_award_has_recipient",
        ),
        db.CheckConstraint(
            "rank > 0",
            name="ck_match_award_rank_positive",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<MatchAward "
            f"match_id={self.cricket_match_id} "
            f"award='{self.award_name}'>"
        )