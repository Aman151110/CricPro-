from app.extensions import db
from app.models.core import BaseModel


class TournamentSquadPlayer(BaseModel):
    """
    Represents a player's registration in a tournament squad.
    """

    __tablename__ = "tournament_squad_players"

    tournament_squad_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_squads.id",
            name="fk_tournament_squad_players_tournament_squad_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_tournament_squad_players_player_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    player_role_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "player_roles.id",
            name="fk_tournament_squad_players_player_role_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    jersey_number = db.Column(
        db.SmallInteger,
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

    is_overseas_player = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_replacement = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    replaced_player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_tournament_squad_players_replaced_player_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    joined_at = db.Column(
        db.Date,
        nullable=True,
    )

    left_at = db.Column(
        db.Date,
        nullable=True,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    tournament_squad = db.relationship(
        "TournamentSquad",
        foreign_keys=[tournament_squad_id],
        back_populates="squad_players",
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        back_populates="tournament_squad_memberships",
        lazy="selectin",
    )

    player_role = db.relationship(
        "PlayerRole",
        foreign_keys=[player_role_id],
        back_populates="tournament_squad_memberships",
        lazy="selectin",
    )

    replaced_player = db.relationship(
        "Player",
        foreign_keys=[replaced_player_id],
        back_populates="tournament_replacement_entries",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_squad_id",
            "player_id",
            name="uq_tournament_squad_player",
        ),
        db.UniqueConstraint(
            "tournament_squad_id",
            "jersey_number",
            name="uq_tournament_squad_jersey_number",
        ),
        db.CheckConstraint(
            """
            jersey_number IS NULL
            OR (
                jersey_number >= 0
                AND jersey_number <= 999
            )
            """,
            name="ck_tournament_squad_jersey_range",
        ),
        db.CheckConstraint(
            "NOT (is_captain AND is_vice_captain)",
            name="ck_squad_player_not_captain_and_vice_captain",
        ),
        db.CheckConstraint(
            """
            joined_at IS NULL
            OR left_at IS NULL
            OR left_at >= joined_at
            """,
            name="ck_squad_player_valid_dates",
        ),
        db.CheckConstraint(
            """
            is_replacement = 0
            OR replaced_player_id IS NOT NULL
            """,
            name="ck_squad_replacement_has_player",
        ),
        db.CheckConstraint(
            """
            replaced_player_id IS NULL
            OR replaced_player_id != player_id
            """,
            name="ck_squad_replacement_different_player",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<TournamentSquadPlayer "
            f"squad_id={self.tournament_squad_id} "
            f"player_id={self.player_id}>"
        )