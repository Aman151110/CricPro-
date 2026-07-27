from app.extensions import db
from .base import BaseModel


class Player(BaseModel):
    """
    Represents a cricket player owned and managed by a CricPro user.
    """

    __tablename__ = "players"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_players_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    batting_style_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "batting_styles.id",
            name="fk_players_batting_style_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    bowling_style_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "bowling_styles.id",
            name="fk_players_bowling_style_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    player_role_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "player_roles.id",
            name="fk_players_player_role_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    player_status_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "player_statuses.id",
            name="fk_players_player_status_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    player_type_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "player_types.id",
            name="fk_players_player_type_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    full_name = db.Column(
        db.String(150),
        nullable=False,
        index=True,
    )

    date_of_birth = db.Column(
        db.Date,
        nullable=True,
    )

    phone = db.Column(
        db.String(20),
        nullable=True,
    )

    email = db.Column(
        db.String(255),
        nullable=True,
    )

    preferred_jersey_number = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    height_cm = db.Column(
        db.Numeric(5, 2),
        nullable=True,
    )

    weight_kg = db.Column(
        db.Numeric(5, 2),
        nullable=True,
    )

    address = db.Column(
        db.Text,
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

    photo_url = db.Column(
        db.String(500),
        nullable=True,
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

    user = db.relationship(
        "User",
        back_populates="players",
        lazy="selectin",
    )

    batting_style = db.relationship(
        "BattingStyle",
        back_populates="players",
        lazy="selectin",
    )

    bowling_style = db.relationship(
        "BowlingStyle",
        back_populates="players",
        lazy="selectin",
    )

    player_role = db.relationship(
        "PlayerRole",
        foreign_keys=[player_role_id],
        back_populates="players",
        lazy="selectin",
    )

    player_status = db.relationship(
        "PlayerStatus",
        back_populates="players",
        lazy="selectin",
    )

    player_type = db.relationship(
        "PlayerType",
        back_populates="players",
        lazy="selectin",
    )

    team_memberships = db.relationship(
        "TeamPlayer",
        foreign_keys="TeamPlayer.player_id",
        back_populates="player",
        lazy="selectin",
)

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

    __table_args__ = (
        db.Index(
            "ix_players_user_name",
            "user_id",
            "full_name",
        ),
        db.CheckConstraint(
            """
            preferred_jersey_number IS NULL
            OR (
                preferred_jersey_number >= 0
                AND preferred_jersey_number <= 999
            )
            """,
            name="ck_players_jersey_number_range",
        ),
        db.CheckConstraint(
            "height_cm IS NULL OR height_cm > 0",
            name="ck_players_height_positive",
        ),
        db.CheckConstraint(
            "weight_kg IS NULL OR weight_kg > 0",
            name="ck_players_weight_positive",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Player id={self.id} "
            f"user_id={self.user_id} "
            f"name='{self.full_name}'>"
        )