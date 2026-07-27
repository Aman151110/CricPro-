from app.extensions import db
from app.models.core import BaseModel


class PlayingXI(BaseModel):
    """
    Represents a player's match-specific selection.

    CricPro supports custom team sizes, so this model is not restricted
    to exactly eleven players.
    """

    __tablename__ = "playing_xi"

    cricket_match_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "matches.id",
            name="fk_playing_xi_cricket_match_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_playing_xi_team_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_playing_xi_player_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    player_role_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "player_roles.id",
            name="fk_playing_xi_player_role_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    batting_position = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    selection_order = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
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

    is_substitute = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_concussion_substitute = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    replaced_player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_playing_xi_replaced_player_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    entered_match_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    left_match_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    notes = db.Column(
        db.Text,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    cricket_match = db.relationship(
        "CricketMatch",
        foreign_keys=[cricket_match_id],
        back_populates="playing_xi_entries",
        lazy="selectin",
    )

    team = db.relationship(
        "Team",
        foreign_keys=[team_id],
        back_populates="playing_xi_entries",
        lazy="selectin",
    )

    player = db.relationship(
        "Player",
        foreign_keys=[player_id],
        back_populates="playing_xi_selections",
        lazy="selectin",
    )

    player_role = db.relationship(
        "PlayerRole",
        foreign_keys=[player_role_id],
        back_populates="playing_xi_entries",
        lazy="selectin",
    )

    replaced_player = db.relationship(
        "Player",
        foreign_keys=[replaced_player_id],
        back_populates="playing_xi_replacement_entries",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "cricket_match_id",
            "team_id",
            "player_id",
            name="uq_playing_xi_match_team_player",
        ),
        db.UniqueConstraint(
            "cricket_match_id",
            "team_id",
            "batting_position",
            name="uq_playing_xi_match_team_batting_position",
        ),
        db.CheckConstraint(
            "batting_position IS NULL OR batting_position > 0",
            name="ck_playing_xi_batting_position_positive",
        ),
        db.CheckConstraint(
            "selection_order >= 0",
            name="ck_playing_xi_selection_order_non_negative",
        ),
        db.CheckConstraint(
            """
            jersey_number IS NULL
            OR (
                jersey_number >= 0
                AND jersey_number <= 999
            )
            """,
            name="ck_playing_xi_jersey_range",
        ),
        db.CheckConstraint(
            "NOT (is_captain AND is_vice_captain)",
            name="ck_playing_xi_not_captain_and_vice",
        ),
        db.CheckConstraint(
            """
            is_concussion_substitute = 0
            OR is_substitute = 1
            """,
            name="ck_playing_xi_concussion_is_substitute",
        ),
        db.CheckConstraint(
            """
            replaced_player_id IS NULL
            OR replaced_player_id != player_id
            """,
            name="ck_playing_xi_replacement_different_player",
        ),
        db.CheckConstraint(
            """
            is_substitute = 0
            OR replaced_player_id IS NOT NULL
            """,
            name="ck_playing_xi_substitute_has_replaced_player",
        ),
        db.CheckConstraint(
            """
            entered_match_at IS NULL
            OR left_match_at IS NULL
            OR left_match_at >= entered_match_at
            """,
            name="ck_playing_xi_valid_match_times",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<PlayingXI "
            f"match_id={self.cricket_match_id} "
            f"team_id={self.team_id} "
            f"player_id={self.player_id}>"
        )