from app.extensions import db
from app.models.core import BaseModel


class TeamPlayer(BaseModel):
    """
    Represents a player's general membership in a team.

    This is the team's regular roster. TournamentSquadPlayer handles
    registration for a specific TournamentEdition, while PlayingXI
    handles selection for a specific match.
    """

    __tablename__ = "team_players"

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_team_players_team_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_team_players_player_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    player_role_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "player_roles.id",
            name="fk_team_players_player_role_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    jersey_number = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    joined_at = db.Column(
        db.Date,
        nullable=True,
    )

    left_at = db.Column(
        db.Date,
        nullable=True,
    )

    is_captain = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_vice_captain = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_wicketkeeper = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    notes = db.Column(
        db.Text,
        nullable=True,
    )

    __table_args__ = (
        db.UniqueConstraint(
            "team_id",
            "player_id",
            name="uq_team_players_team_player",
        ),
        db.UniqueConstraint(
            "team_id",
            "jersey_number",
            name="uq_team_players_team_jersey",
        ),
        db.CheckConstraint(
            """
            jersey_number IS NULL
            OR (
                jersey_number >= 0
                AND jersey_number <= 999
            )
            """,
            name="ck_team_players_jersey_range",
        ),
        db.CheckConstraint(
            "NOT (is_captain AND is_vice_captain)",
            name="ck_team_players_not_captain_and_vice",
        ),
        db.CheckConstraint(
            """
            joined_at IS NULL
            OR left_at IS NULL
            OR left_at >= joined_at
            """,
            name="ck_team_players_valid_dates",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<TeamPlayer team_id={self.team_id} "
            f"player_id={self.player_id} "
            f"active={self.is_active}>"
        )