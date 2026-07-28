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

    # ---------------------------------------------------------------
    # Core relationships
    # ---------------------------------------------------------------

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="players",
        lazy="selectin",
    )

    batting_style = db.relationship(
        "BattingStyle",
        foreign_keys=[batting_style_id],
        back_populates="players",
        lazy="selectin",
    )

    bowling_style = db.relationship(
        "BowlingStyle",
        foreign_keys=[bowling_style_id],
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
        foreign_keys=[player_status_id],
        back_populates="players",
        lazy="selectin",
    )

    player_type = db.relationship(
        "PlayerType",
        foreign_keys=[player_type_id],
        back_populates="players",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Team and tournament relationships
    # ---------------------------------------------------------------

    team_memberships = db.relationship(
        "TeamPlayer",
        foreign_keys="TeamPlayer.player_id",
        back_populates="player",
        lazy="selectin",
    )

    tournament_squad_memberships = db.relationship(
        "TournamentSquadPlayer",
        foreign_keys="TournamentSquadPlayer.player_id",
        back_populates="player",
        lazy="selectin",
    )

    tournament_replacement_entries = db.relationship(
        "TournamentSquadPlayer",
        foreign_keys="TournamentSquadPlayer.replaced_player_id",
        back_populates="replaced_player",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Awards
    # ---------------------------------------------------------------

    match_awards = db.relationship(
        "MatchAward",
        foreign_keys="MatchAward.player_id",
        back_populates="player",
        lazy="selectin",
    )

    tournament_awards = db.relationship(
        "TournamentAward",
        foreign_keys="TournamentAward.player_id",
        back_populates="player",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Playing XI
    # ---------------------------------------------------------------

    playing_xi_selections = db.relationship(
        "PlayingXI",
        foreign_keys="PlayingXI.player_id",
        back_populates="player",
        lazy="selectin",
    )

    playing_xi_replacement_entries = db.relationship(
        "PlayingXI",
        foreign_keys="PlayingXI.replaced_player_id",
        back_populates="replaced_player",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Overs
    # ---------------------------------------------------------------

    bowled_overs = db.relationship(
        "Over",
        foreign_keys="Over.bowler_id",
        back_populates="bowler",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Batting scorecards
    # ---------------------------------------------------------------

    batting_scorecard_entries = db.relationship(
        "BattingInnings",
        foreign_keys="BattingInnings.player_id",
        back_populates="player",
        lazy="selectin",
    )

    wickets_as_dismissing_bowler = db.relationship(
        "BattingInnings",
        foreign_keys="BattingInnings.dismissed_by_bowler_id",
        back_populates="dismissed_by_bowler",
        lazy="selectin",
    )

    dismissals_as_fielder = db.relationship(
        "BattingInnings",
        foreign_keys="BattingInnings.fielder_id",
        back_populates="fielder",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Bowling and fielding scorecards
    # ---------------------------------------------------------------

    bowling_scorecard_entries = db.relationship(
        "BowlingInnings",
        foreign_keys="BowlingInnings.player_id",
        back_populates="player",
        lazy="selectin",
    )

    fielding_scorecard_entries = db.relationship(
        "FieldingInnings",
        foreign_keys="FieldingInnings.player_id",
        back_populates="player",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Partnerships
    # ---------------------------------------------------------------

    partnerships_as_batter_one = db.relationship(
        "Partnership",
        foreign_keys="Partnership.batter_one_id",
        back_populates="batter_one",
        lazy="selectin",
    )

    partnerships_as_batter_two = db.relationship(
        "Partnership",
        foreign_keys="Partnership.batter_two_id",
        back_populates="batter_two",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Fall of wickets
    # ---------------------------------------------------------------

    fall_of_wicket_entries = db.relationship(
        "FallOfWicket",
        foreign_keys="FallOfWicket.dismissed_player_id",
        back_populates="dismissed_player",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Ball-event relationships
    # ---------------------------------------------------------------

    ball_events_as_striker = db.relationship(
        "BallEvent",
        foreign_keys="BallEvent.striker_id",
        back_populates="striker",
        lazy="selectin",
    )

    ball_events_as_non_striker = db.relationship(
        "BallEvent",
        foreign_keys="BallEvent.non_striker_id",
        back_populates="non_striker",
        lazy="selectin",
    )

    ball_events_as_bowler = db.relationship(
        "BallEvent",
        foreign_keys="BallEvent.bowler_id",
        back_populates="bowler",
        lazy="selectin",
    )

    ball_events_as_dismissed_player = db.relationship(
        "BallEvent",
        foreign_keys="BallEvent.dismissed_player_id",
        back_populates="dismissed_player",
        lazy="selectin",
    )

    ball_events_as_fielder = db.relationship(
        "BallEvent",
        foreign_keys="BallEvent.fielder_id",
        back_populates="fielder",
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