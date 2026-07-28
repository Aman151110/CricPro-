from app.extensions import db
from app.models.core import BaseModel


class BallEvent(BaseModel):
    """
    Represents one recorded delivery in a cricket innings.

    A delivery may be legal or illegal. Wides and no-balls increase the
    delivery sequence but do not necessarily increase the legal-ball count.
    """

    __tablename__ = "ball_events"

    # ---------------------------------------------------------------
    # Parent foreign keys
    # ---------------------------------------------------------------

    innings_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "innings.id",
            name="fk_ball_events_innings_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    over_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "overs.id",
            name="fk_ball_events_over_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    # ---------------------------------------------------------------
    # Player foreign keys
    # ---------------------------------------------------------------

    striker_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_ball_events_striker_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    non_striker_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_ball_events_non_striker_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    bowler_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_ball_events_bowler_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    dismissed_player_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_ball_events_dismissed_player_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    fielder_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_ball_events_fielder_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    # ---------------------------------------------------------------
    # Reference foreign keys
    # ---------------------------------------------------------------

    extra_type_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "extra_types.id",
            name="fk_ball_events_extra_type_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    dismissal_type_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "dismissal_types.id",
            name="fk_ball_events_dismissal_type_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    # ---------------------------------------------------------------
    # Audit foreign keys
    # ---------------------------------------------------------------

    created_by_user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_ball_events_created_by_user_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    updated_by_user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_ball_events_updated_by_user_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    # ---------------------------------------------------------------
    # Delivery numbering
    # ---------------------------------------------------------------

    delivery_number = db.Column(
        db.Integer,
        nullable=False,
    )

    ball_number_in_over = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    legal_ball_number_in_over = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # Runs
    # ---------------------------------------------------------------

    batter_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    extra_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    total_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    wide_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    no_ball_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    bye_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    leg_bye_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    penalty_runs = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    # ---------------------------------------------------------------
    # Delivery state
    # ---------------------------------------------------------------

    is_legal_delivery = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    is_dot_ball = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_boundary = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_four = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_six = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_free_hit = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_powerplay = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    # ---------------------------------------------------------------
    # Wicket state
    # ---------------------------------------------------------------

    is_wicket = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    is_bowler_wicket = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    wicket_number = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    dismissal_text = db.Column(
        db.String(255),
        nullable=True,
    )

    # ---------------------------------------------------------------
    # Delivery details
    # ---------------------------------------------------------------

    commentary = db.Column(
        db.Text,
        nullable=True,
    )

    correction_reason = db.Column(
        db.Text,
        nullable=True,
    )

    occurred_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    is_corrected = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    # ---------------------------------------------------------------
    # Parent relationships
    # ---------------------------------------------------------------

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="ball_events",
        lazy="selectin",
    )

    over = db.relationship(
        "Over",
        foreign_keys=[over_id],
        back_populates="ball_events",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Player relationships
    # ---------------------------------------------------------------

    striker = db.relationship(
        "Player",
        foreign_keys=[striker_id],
        back_populates="ball_events_as_striker",
        lazy="selectin",
    )

    non_striker = db.relationship(
        "Player",
        foreign_keys=[non_striker_id],
        back_populates="ball_events_as_non_striker",
        lazy="selectin",
    )

    bowler = db.relationship(
        "Player",
        foreign_keys=[bowler_id],
        back_populates="ball_events_as_bowler",
        lazy="selectin",
    )

    dismissed_player = db.relationship(
        "Player",
        foreign_keys=[dismissed_player_id],
        back_populates="ball_events_as_dismissed_player",
        lazy="selectin",
    )

    fielder = db.relationship(
        "Player",
        foreign_keys=[fielder_id],
        back_populates="ball_events_as_fielder",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Reference relationships
    # ---------------------------------------------------------------

    extra_type = db.relationship(
        "ExtraType",
        foreign_keys=[extra_type_id],
        back_populates="ball_events",
        lazy="selectin",
    )

    dismissal_type = db.relationship(
        "DismissalType",
        foreign_keys=[dismissal_type_id],
        back_populates="ball_events",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Audit-user relationships
    # ---------------------------------------------------------------

    created_by_user = db.relationship(
        "User",
        foreign_keys=[created_by_user_id],
        backref=db.backref(
            "created_ball_events",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    updated_by_user = db.relationship(
        "User",
        foreign_keys=[updated_by_user_id],
        backref=db.backref(
            "updated_ball_events",
            lazy="selectin",
        ),
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Constraints
    # ---------------------------------------------------------------

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "delivery_number",
            name="uq_ball_events_innings_delivery_number",
        ),
        db.UniqueConstraint(
            "over_id",
            "ball_number_in_over",
            name="uq_ball_events_over_ball_number",
        ),
        db.Index(
            "ix_ball_events_innings_over_delivery",
            "innings_id",
            "over_id",
            "delivery_number",
        ),
        db.CheckConstraint(
            "delivery_number > 0",
            name="ck_ball_events_delivery_number_positive",
        ),
        db.CheckConstraint(
            "ball_number_in_over > 0",
            name="ck_ball_events_ball_number_positive",
        ),
        db.CheckConstraint(
            """
            legal_ball_number_in_over IS NULL
            OR legal_ball_number_in_over > 0
            """,
            name="ck_ball_events_legal_ball_number_positive",
        ),
        db.CheckConstraint(
            "striker_id != non_striker_id",
            name="ck_ball_events_different_batters",
        ),
        db.CheckConstraint(
            "bowler_id != striker_id",
            name="ck_ball_events_bowler_not_striker",
        ),
        db.CheckConstraint(
            "bowler_id != non_striker_id",
            name="ck_ball_events_bowler_not_non_striker",
        ),
        db.CheckConstraint(
            "batter_runs >= 0",
            name="ck_ball_events_batter_runs_non_negative",
        ),
        db.CheckConstraint(
            "extra_runs >= 0",
            name="ck_ball_events_extra_runs_non_negative",
        ),
        db.CheckConstraint(
            "total_runs >= 0",
            name="ck_ball_events_total_runs_non_negative",
        ),
        db.CheckConstraint(
            "wide_runs >= 0",
            name="ck_ball_events_wide_runs_non_negative",
        ),
        db.CheckConstraint(
            "no_ball_runs >= 0",
            name="ck_ball_events_no_ball_runs_non_negative",
        ),
        db.CheckConstraint(
            "bye_runs >= 0",
            name="ck_ball_events_bye_runs_non_negative",
        ),
        db.CheckConstraint(
            "leg_bye_runs >= 0",
            name="ck_ball_events_leg_bye_runs_non_negative",
        ),
        db.CheckConstraint(
            "penalty_runs >= 0",
            name="ck_ball_events_penalty_runs_non_negative",
        ),
        db.CheckConstraint(
            """
            extra_runs
            = wide_runs
            + no_ball_runs
            + bye_runs
            + leg_bye_runs
            + penalty_runs
            """,
            name="ck_ball_events_extra_runs_consistent",
        ),
        db.CheckConstraint(
            "total_runs = batter_runs + extra_runs",
            name="ck_ball_events_total_runs_consistent",
        ),
        db.CheckConstraint(
            "NOT (is_four = 1 AND is_six = 1)",
            name="ck_ball_events_not_four_and_six",
        ),
        db.CheckConstraint(
            "is_four = 0 OR is_boundary = 1",
            name="ck_ball_events_four_is_boundary",
        ),
        db.CheckConstraint(
            "is_six = 0 OR is_boundary = 1",
            name="ck_ball_events_six_is_boundary",
        ),
        db.CheckConstraint(
            """
            is_dot_ball = 0
            OR total_runs = 0
            """,
            name="ck_ball_events_dot_ball_has_zero_runs",
        ),
        db.CheckConstraint(
            """
            is_wicket = 1
            OR dismissed_player_id IS NULL
            """,
            name="ck_ball_events_non_wicket_has_no_dismissed_player",
        ),
        db.CheckConstraint(
            """
            is_wicket = 1
            OR dismissal_type_id IS NULL
            """,
            name="ck_ball_events_non_wicket_has_no_dismissal",
        ),
        db.CheckConstraint(
            """
            is_wicket = 0
            OR dismissed_player_id IS NOT NULL
            """,
            name="ck_ball_events_wicket_has_dismissed_player",
        ),
        db.CheckConstraint(
            """
            wicket_number IS NULL
            OR wicket_number > 0
            """,
            name="ck_ball_events_wicket_number_positive",
        ),
        db.CheckConstraint(
            """
            is_bowler_wicket = 0
            OR is_wicket = 1
            """,
            name="ck_ball_events_bowler_wicket_is_wicket",
        ),
        db.CheckConstraint(
            """
            is_corrected = 0
            OR correction_reason IS NOT NULL
            """,
            name="ck_ball_events_correction_has_reason",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<BallEvent id={self.id} "
            f"innings_id={self.innings_id} "
            f"over_id={self.over_id} "
            f"delivery={self.delivery_number} "
            f"runs={self.total_runs} "
            f"wicket={self.is_wicket}>"
        )