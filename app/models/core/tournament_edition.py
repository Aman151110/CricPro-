from app.extensions import db
from .base import BaseModel


class TournamentEdition(BaseModel):
    """
    Represents a specific edition of a tournament.

    Example:
        Tournament: IPL
        TournamentEdition: IPL 2026
    """

    __tablename__ = "tournament_editions"

    tournament_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournaments.id",
            name="fk_tournament_editions_tournament_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    match_format_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "match_formats.id",
            name="fk_tournament_editions_match_format_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    tournament_status_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_statuses.id",
            name="fk_tournament_editions_tournament_status_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    name = db.Column(
        db.String(150),
        nullable=False,
    )

    edition_year = db.Column(
        db.SmallInteger,
        nullable=False,
        index=True,
    )

    start_date = db.Column(
        db.Date,
        nullable=True,
    )

    end_date = db.Column(
        db.Date,
        nullable=True,
    )

    registration_opens_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    registration_closes_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    minimum_teams = db.Column(
        db.SmallInteger,
        nullable=False,
        default=2,
    )

    maximum_teams = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    minimum_squad_size = db.Column(
        db.SmallInteger,
        nullable=False,
        default=3,
    )

    maximum_squad_size = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    points_per_win = db.Column(
        db.Numeric(6, 2),
        nullable=False,
        default=2,
    )

    points_per_tie = db.Column(
        db.Numeric(6, 2),
        nullable=False,
        default=1,
    )

    points_per_no_result = db.Column(
        db.Numeric(6, 2),
        nullable=False,
        default=1,
    )

    bonus_points_enabled = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    has_group_stage = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    has_knockout_stage = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    notes = db.Column(
        db.Text,
        nullable=True,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    tournament = db.relationship(
        "Tournament",
        back_populates="editions",
        lazy="selectin",
    )

    match_format = db.relationship(
        "MatchFormat",
        back_populates="tournament_editions",
        lazy="selectin",
    )

    tournament_status = db.relationship(
        "TournamentStatus",
        back_populates="tournament_editions",
        lazy="selectin",
    )

    matches = db.relationship(
        "CricketMatch",
        back_populates="tournament_edition",
        lazy="selectin",
        passive_deletes=True,
    )

    registered_teams = db.relationship(
        "TournamentTeam",
        foreign_keys="TournamentTeam.tournament_edition_id",
        back_populates="tournament_edition",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    stages = db.relationship(
        "TournamentStage",
        foreign_keys="TournamentStage.tournament_edition_id",
        back_populates="tournament_edition",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    tournament_squads = db.relationship(
        "TournamentSquad",
        foreign_keys="TournamentSquad.tournament_edition_id",
        back_populates="tournament_edition",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    awards = db.relationship(
        "TournamentAward",
        foreign_keys="TournamentAward.tournament_edition_id",
        back_populates="tournament_edition",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_id",
            "edition_year",
            name="uq_tournament_editions_tournament_year",
        ),
        db.UniqueConstraint(
            "tournament_id",
            "name",
            name="uq_tournament_editions_tournament_name",
        ),
        db.CheckConstraint(
            """
            edition_year >= 1700
            AND edition_year <= 2500
            """,
            name="ck_tournament_editions_year_range",
        ),
        db.CheckConstraint(
            "minimum_teams >= 2",
            name="ck_tournament_editions_minimum_teams",
        ),
        db.CheckConstraint(
            """
            maximum_teams IS NULL
            OR maximum_teams >= minimum_teams
            """,
            name="ck_tournament_editions_valid_maximum_teams",
        ),
        db.CheckConstraint(
            "minimum_squad_size >= 3",
            name="ck_tournament_editions_minimum_squad_size",
        ),
        db.CheckConstraint(
            """
            maximum_squad_size IS NULL
            OR maximum_squad_size >= minimum_squad_size
            """,
            name="ck_tournament_editions_valid_maximum_squad_size",
        ),
        db.CheckConstraint(
            "points_per_win >= 0",
            name="ck_tournament_editions_win_points_non_negative",
        ),
        db.CheckConstraint(
            "points_per_tie >= 0",
            name="ck_tournament_editions_tie_points_non_negative",
        ),
        db.CheckConstraint(
            "points_per_no_result >= 0",
            name="ck_tournament_editions_nr_points_non_negative",
        ),
        db.CheckConstraint(
            """
            start_date IS NULL
            OR end_date IS NULL
            OR end_date >= start_date
            """,
            name="ck_tournament_editions_valid_dates",
        ),
        db.CheckConstraint(
            """
            registration_opens_at IS NULL
            OR registration_closes_at IS NULL
            OR registration_closes_at >= registration_opens_at
            """,
            name="ck_tournament_editions_valid_registration_dates",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<TournamentEdition id={self.id} "
            f"tournament_id={self.tournament_id} "
            f"name='{self.name}'>"
        )