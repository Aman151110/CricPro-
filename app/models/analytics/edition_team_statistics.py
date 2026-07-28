from app.extensions import db
from app.models.core import BaseModel


class EditionTeamStatistics(BaseModel):
    """
    Stores a team's points-table and aggregate performance for an edition.
    """

    __tablename__ = "edition_team_statistics"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_edition_team_statistics_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    tournament_edition_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_editions.id",
            name="fk_edition_team_statistics_edition_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_edition_team_statistics_team_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    matches_played = db.Column(db.Integer, nullable=False, default=0)
    matches_won = db.Column(db.Integer, nullable=False, default=0)
    matches_lost = db.Column(db.Integer, nullable=False, default=0)
    matches_tied = db.Column(db.Integer, nullable=False, default=0)
    no_results = db.Column(db.Integer, nullable=False, default=0)

    points = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    net_run_rate = db.Column(
        db.Numeric(12, 4),
        nullable=False,
        default=0,
    )

    runs_scored = db.Column(db.Integer, nullable=False, default=0)
    legal_balls_faced = db.Column(db.Integer, nullable=False, default=0)

    runs_conceded = db.Column(db.Integer, nullable=False, default=0)
    legal_balls_bowled = db.Column(db.Integer, nullable=False, default=0)

    wickets_lost = db.Column(db.Integer, nullable=False, default=0)
    wickets_taken = db.Column(db.Integer, nullable=False, default=0)

    table_position = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    is_qualified = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_champion = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    last_recalculated_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        backref=db.backref(
            "edition_team_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    tournament_edition = db.relationship(
        "TournamentEdition",
        foreign_keys=[tournament_edition_id],
        backref=db.backref(
            "team_statistics_entries",
            lazy="selectin",
            cascade="all, delete-orphan",
            passive_deletes=True,
        ),
        lazy="selectin",
    )

    team = db.relationship(
        "Team",
        foreign_keys=[team_id],
        backref=db.backref(
            "edition_team_statistics_entries",
            lazy="selectin",
            cascade="all, delete-orphan",
            passive_deletes=True,
        ),
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_edition_id",
            "team_id",
            name="uq_edition_team_statistics_edition_team",
        ),
        db.Index(
            "ix_edition_team_statistics_table",
            "tournament_edition_id",
            "table_position",
        ),
        db.CheckConstraint(
            """
            matches_played >= 0
            AND matches_won >= 0
            AND matches_lost >= 0
            AND matches_tied >= 0
            AND no_results >= 0
            """,
            name="ck_edition_team_statistics_match_counts",
        ),
        db.CheckConstraint(
            """
            matches_played
            = matches_won
            + matches_lost
            + matches_tied
            + no_results
            """,
            name="ck_edition_team_statistics_match_total",
        ),
        db.CheckConstraint(
            "points >= 0",
            name="ck_edition_team_statistics_points",
        ),
        db.CheckConstraint(
            """
            runs_scored >= 0
            AND legal_balls_faced >= 0
            AND runs_conceded >= 0
            AND legal_balls_bowled >= 0
            AND wickets_lost >= 0
            AND wickets_taken >= 0
            """,
            name="ck_edition_team_statistics_performance_counts",
        ),
        db.CheckConstraint(
            "table_position IS NULL OR table_position > 0",
            name="ck_edition_team_statistics_position",
        ),
        db.CheckConstraint(
            "is_champion = 0 OR is_qualified = 1",
            name="ck_edition_team_statistics_champion_qualified",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<EditionTeamStatistics "
            f"edition_id={self.tournament_edition_id} "
            f"team_id={self.team_id} "
            f"points={self.points}>"
        )