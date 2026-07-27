from app.extensions import db
from .base import BaseModel


class Team(BaseModel):
    """
    Represents a cricket team managed by a CricPro user.
    """

    __tablename__ = "teams"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_teams_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    name = db.Column(
        db.String(150),
        nullable=False,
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

    logo_url = db.Column(
        db.String(500),
        nullable=True,
    )

    primary_color = db.Column(
        db.String(20),
        nullable=True,
    )

    secondary_color = db.Column(
        db.String(20),
        nullable=True,
    )

    city = db.Column(
        db.String(100),
        nullable=True,
    )

    state = db.Column(
        db.String(100),
        nullable=True,
    )

    country = db.Column(
        db.String(100),
        nullable=True,
    )

    founded_year = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    # ---------------------------------------------------------------
    # Core ORM relationships
    # ---------------------------------------------------------------

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="teams",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Match-participant relationships
    # ---------------------------------------------------------------

    matches_as_team_one = db.relationship(
        "CricketMatch",
        foreign_keys="CricketMatch.team_one_id",
        back_populates="team_one",
        lazy="selectin",
    )

    matches_as_team_two = db.relationship(
        "CricketMatch",
        foreign_keys="CricketMatch.team_two_id",
        back_populates="team_two",
        lazy="selectin",
    )

    toss_won_matches = db.relationship(
        "CricketMatch",
        foreign_keys="CricketMatch.toss_winner_team_id",
        back_populates="toss_winner_team",
        lazy="selectin",
    )

    won_matches = db.relationship(
        "CricketMatch",
        foreign_keys="CricketMatch.winner_team_id",
        back_populates="winner_team",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # General roster relationships
    # ---------------------------------------------------------------

    team_memberships = db.relationship(
        "TeamPlayer",
        foreign_keys="TeamPlayer.team_id",
        back_populates="team",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Tournament-registration relationships
    # ---------------------------------------------------------------

    tournament_registrations = db.relationship(
        "TournamentTeam",
        foreign_keys="TournamentTeam.team_id",
        back_populates="team",
        lazy="selectin",
    )

    tournament_group_assignments = db.relationship(
        "TournamentGroupTeam",
        foreign_keys="TournamentGroupTeam.team_id",
        back_populates="team",
        lazy="selectin",
    )

    tournament_squads = db.relationship(
        "TournamentSquad",
        foreign_keys="TournamentSquad.team_id",
        back_populates="team",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Award relationships
    # ---------------------------------------------------------------

    match_awards = db.relationship(
        "MatchAward",
        foreign_keys="MatchAward.team_id",
        back_populates="team",
        lazy="selectin",
    )

    tournament_awards = db.relationship(
        "TournamentAward",
        foreign_keys="TournamentAward.team_id",
        back_populates="team",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Playing XI relationships
    # ---------------------------------------------------------------

    playing_xi_entries = db.relationship(
        "PlayingXI",
        foreign_keys="PlayingXI.team_id",
        back_populates="team",
        lazy="selectin",
    )

    innings_as_batting_team = db.relationship(
    "Innings",
    foreign_keys="Innings.batting_team_id",
    back_populates="batting_team",
    lazy="selectin",
    )

    innings_as_bowling_team = db.relationship(
        "Innings",
        foreign_keys="Innings.bowling_team_id",
        back_populates="bowling_team",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "name",
            name="uq_teams_user_name",
        ),
        db.UniqueConstraint(
            "user_id",
            "short_name",
            name="uq_teams_user_short_name",
        ),
        db.CheckConstraint(
            """
            founded_year IS NULL
            OR (
                founded_year >= 1700
                AND founded_year <= 2500
            )
            """,
            name="ck_teams_founded_year_range",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Team id={self.id} "
            f"user_id={self.user_id} "
            f"name='{self.name}'>"
        )