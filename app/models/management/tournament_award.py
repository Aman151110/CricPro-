from app.extensions import db
from app.models.core import BaseModel


class TournamentAward(BaseModel):
    """
    Stores an award for a TournamentEdition.

    Examples:
        Player of the Tournament
        Leading Run Scorer
        Leading Wicket Taker
        Best Fielder
        Fair Play Award
    """

    __tablename__ = "tournament_awards"

    tournament_edition_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_editions.id",
            name="fk_tournament_awards_tournament_edition_id",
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
            name="fk_tournament_awards_player_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_tournament_awards_team_id",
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

    statistic_value = db.Column(
        db.Numeric(14, 4),
        nullable=True,
    )

    statistic_label = db.Column(
        db.String(100),
        nullable=True,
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

    tournament_edition = db.relationship(
        "TournamentEdition",
        foreign_keys=[tournament_edition_id],
        back_populates="awards",
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        back_populates="tournament_awards",
        lazy="selectin",
    )

    team = db.relationship(
        "Team",
        foreign_keys=[team_id],
        back_populates="tournament_awards",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_edition_id",
            "award_code",
            "player_id",
            "team_id",
            name="uq_tournament_award_recipient",
        ),
        db.CheckConstraint(
            "player_id IS NOT NULL OR team_id IS NOT NULL",
            name="ck_tournament_award_has_recipient",
        ),
        db.CheckConstraint(
            "rank > 0",
            name="ck_tournament_award_rank_positive",
        ),
        db.CheckConstraint(
            """
            statistic_value IS NULL
            OR statistic_value >= 0
            """,
            name="ck_tournament_award_statistic_non_negative",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<TournamentAward "
            f"edition_id={self.tournament_edition_id} "
            f"award='{self.award_name}'>"
        )