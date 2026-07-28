from app.extensions import db
from app.models.core import BaseModel


class EditionBattingStatistics(BaseModel):
    """
    Stores one player's batting statistics for a TournamentEdition.
    """

    __tablename__ = "edition_batting_statistics"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_edition_batting_statistics_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    tournament_edition_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_editions.id",
            name="fk_edition_batting_statistics_edition_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_edition_batting_statistics_player_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_edition_batting_statistics_team_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    matches_played = db.Column(db.Integer, nullable=False, default=0)
    innings_played = db.Column(db.Integer, nullable=False, default=0)
    not_outs = db.Column(db.Integer, nullable=False, default=0)

    runs = db.Column(db.Integer, nullable=False, default=0)
    balls_faced = db.Column(db.Integer, nullable=False, default=0)
    highest_score = db.Column(db.Integer, nullable=False, default=0)

    batting_average = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    strike_rate = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    hundreds = db.Column(db.Integer, nullable=False, default=0)
    fifties = db.Column(db.Integer, nullable=False, default=0)
    thirties = db.Column(db.Integer, nullable=False, default=0)
    ducks = db.Column(db.Integer, nullable=False, default=0)

    fours = db.Column(db.Integer, nullable=False, default=0)
    sixes = db.Column(db.Integer, nullable=False, default=0)

    player_of_match_awards = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    last_recalculated_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        backref=db.backref(
            "edition_batting_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    tournament_edition = db.relationship(
        "TournamentEdition",
        foreign_keys=[tournament_edition_id],
        backref=db.backref(
            "batting_statistics_entries",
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
            "edition_batting_statistics_entries",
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
            "edition_batting_statistics_entries",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_edition_id",
            "player_id",
            name="uq_edition_batting_statistics_edition_player",
        ),
        db.Index(
            "ix_edition_batting_statistics_edition_runs",
            "tournament_edition_id",
            "runs",
        ),
        db.CheckConstraint(
            """
            matches_played >= 0
            AND innings_played >= 0
            AND not_outs >= 0
            AND not_outs <= innings_played
            """,
            name="ck_edition_batting_statistics_match_counts",
        ),
        db.CheckConstraint(
            """
            runs >= 0
            AND balls_faced >= 0
            AND highest_score >= 0
            AND batting_average >= 0
            AND strike_rate >= 0
            """,
            name="ck_edition_batting_statistics_values",
        ),
        db.CheckConstraint(
            """
            hundreds >= 0
            AND fifties >= 0
            AND thirties >= 0
            AND ducks >= 0
            AND fours >= 0
            AND sixes >= 0
            AND player_of_match_awards >= 0
            """,
            name="ck_edition_batting_statistics_counts",
        ),
        db.CheckConstraint(
            "fours * 4 + sixes * 6 <= runs",
            name="ck_edition_batting_statistics_boundaries",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<EditionBattingStatistics "
            f"edition_id={self.tournament_edition_id} "
            f"player_id={self.player_id} "
            f"runs={self.runs}>"
        )