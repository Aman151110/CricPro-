from app.extensions import db
from app.models.core import BaseModel


class EditionBowlingStatistics(BaseModel):
    """
    Stores one player's bowling statistics for a TournamentEdition.
    """

    __tablename__ = "edition_bowling_statistics"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_edition_bowling_statistics_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    tournament_edition_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_editions.id",
            name="fk_edition_bowling_statistics_edition_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_edition_bowling_statistics_player_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_edition_bowling_statistics_team_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    matches_played = db.Column(db.Integer, nullable=False, default=0)
    innings_bowled = db.Column(db.Integer, nullable=False, default=0)

    legal_balls = db.Column(db.Integer, nullable=False, default=0)
    total_deliveries = db.Column(db.Integer, nullable=False, default=0)

    runs_conceded = db.Column(db.Integer, nullable=False, default=0)
    wickets = db.Column(db.Integer, nullable=False, default=0)
    maidens = db.Column(db.Integer, nullable=False, default=0)
    dot_balls = db.Column(db.Integer, nullable=False, default=0)

    wides = db.Column(db.Integer, nullable=False, default=0)
    no_balls = db.Column(db.Integer, nullable=False, default=0)

    best_bowling_wickets = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    best_bowling_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    bowling_average = db.Column(
        db.Numeric(10, 2),
        nullable=True,
    )

    economy_rate = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    bowling_strike_rate = db.Column(
        db.Numeric(10, 2),
        nullable=True,
    )

    four_wicket_hauls = db.Column(db.Integer, nullable=False, default=0)
    five_wicket_hauls = db.Column(db.Integer, nullable=False, default=0)

    last_recalculated_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        backref=db.backref(
            "edition_bowling_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    tournament_edition = db.relationship(
        "TournamentEdition",
        foreign_keys=[tournament_edition_id],
        backref=db.backref(
            "bowling_statistics_entries",
            lazy="selectin",
            cascade="all, delete-orphan",
            passive_deletes=True,
        ),
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        backref=db.backref(
            "edition_bowling_statistics_entries",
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
            "edition_bowling_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_edition_id",
            "player_id",
            name="uq_edition_bowling_statistics_edition_player",
        ),
        db.Index(
            "ix_edition_bowling_statistics_edition_wickets",
            "tournament_edition_id",
            "wickets",
        ),
        db.CheckConstraint(
            """
            matches_played >= 0
            AND innings_bowled >= 0
            """,
            name="ck_edition_bowling_statistics_match_counts",
        ),
        db.CheckConstraint(
            """
            legal_balls >= 0
            AND total_deliveries >= 0
            AND legal_balls <= total_deliveries
            """,
            name="ck_edition_bowling_statistics_deliveries",
        ),
        db.CheckConstraint(
            """
            runs_conceded >= 0
            AND wickets >= 0
            AND maidens >= 0
            AND dot_balls >= 0
            AND wides >= 0
            AND no_balls >= 0
            """,
            name="ck_edition_bowling_statistics_counts",
        ),
        db.CheckConstraint(
            "dot_balls <= legal_balls",
            name="ck_edition_bowling_statistics_dots",
        ),
        db.CheckConstraint(
            """
            best_bowling_wickets >= 0
            AND best_bowling_runs >= 0
            """,
            name="ck_edition_bowling_statistics_best_figures",
        ),
        db.CheckConstraint(
            "bowling_average IS NULL OR bowling_average >= 0",
            name="ck_edition_bowling_statistics_average",
        ),
        db.CheckConstraint(
            "economy_rate >= 0",
            name="ck_edition_bowling_statistics_economy",
        ),
        db.CheckConstraint(
            """
            bowling_strike_rate IS NULL
            OR bowling_strike_rate >= 0
            """,
            name="ck_edition_bowling_statistics_strike_rate",
        ),
        db.CheckConstraint(
            """
            four_wicket_hauls >= 0
            AND five_wicket_hauls >= 0
            """,
            name="ck_edition_bowling_statistics_hauls",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<EditionBowlingStatistics "
            f"edition_id={self.tournament_edition_id} "
            f"player_id={self.player_id} "
            f"wickets={self.wickets}>"
        )