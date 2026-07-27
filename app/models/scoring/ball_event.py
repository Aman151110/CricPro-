from app.extensions import db
from app.models.core import BaseModel


class BallEvent(BaseModel):
    """
    Represents one recorded delivery or scoring event in an innings.

    BallEvent is the primary source of truth for CricPro's scoring system.
    Innings totals, scorecards, partnerships, fall of wickets, and player
    statistics will eventually be calculated from these records.
    """

    __tablename__ = "ball_events"

    # ------------------------------------------------------------------
    # Event identity and delivery position
    # ------------------------------------------------------------------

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

    sequence_number = db.Column(
        db.Integer,
        nullable=False,
    )

    over_number = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    ball_in_over = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    legal_ball_number = db.Column(
        db.Integer,
        nullable=True,
    )

    # ------------------------------------------------------------------
    # Players involved
    # ------------------------------------------------------------------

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

    # ------------------------------------------------------------------
    # Runs scored
    # ------------------------------------------------------------------

    runs_off_bat = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    wide_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    no_ball_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    bye_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    leg_bye_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    penalty_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    # Optional primary classification of the extra.
    extra_type_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "extra_types.id",
        name="fk_ball_events_extra_type_id",
        ondelete="RESTRICT",
    ),
    nullable=True,
    index=True,
)

    # ------------------------------------------------------------------
    # Delivery state
    # ------------------------------------------------------------------

    is_legal_delivery = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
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

    # True when the batters changed ends after the event.
    strike_rotated = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    # ------------------------------------------------------------------
    # Wicket information
    # ------------------------------------------------------------------

    is_wicket = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    dismissed_player_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "players.id",
        name="fk_ball_events_dismissed_player_id",
        ondelete="RESTRICT",
    ),
    nullable=True,
    index=True,
)

    dismissal_type_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "dismissal_types.id",
            name="fk_ball_events_dismissal_type_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    credited_bowler_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_ball_events_credited_bowler_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    primary_fielder_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_ball_events_primary_fielder_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    secondary_fielder_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "players.id",
            name="fk_ball_events_secondary_fielder_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    dismissal_text = db.Column(
        db.String(255),
        nullable=True,
    )

    # Some dismissals, such as run out, do not count as a bowler wicket.
    is_bowler_wicket = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    # ------------------------------------------------------------------
    # Score snapshot after the event
    # ------------------------------------------------------------------

    innings_runs_after = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    innings_wickets_after = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    striker_runs_after = db.Column(
        db.Integer,
        nullable=True,
    )

    striker_balls_after = db.Column(
        db.Integer,
        nullable=True,
    )

    bowler_runs_after = db.Column(
        db.Integer,
        nullable=True,
    )

    bowler_wickets_after = db.Column(
        db.Integer,
        nullable=True,
    )

    # ------------------------------------------------------------------
    # Commentary and auditing
    # ------------------------------------------------------------------

    commentary = db.Column(
        db.Text,
        nullable=True,
    )

    short_commentary = db.Column(
        db.String(255),
        nullable=True,
    )

    recorded_by_user_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "users.id",
        name="fk_ball_events_recorded_by_user_id",
        ondelete="SET NULL",
    ),
    nullable=True,
    index=True,
)

    corrected_by_user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_ball_events_corrected_by_user_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    is_corrected = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_void = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    correction_reason = db.Column(
        db.Text,
        nullable=True,
    )

    innings = db.relationship(
    "Innings",
    foreign_keys=[innings_id],
    back_populates="ball_events",
    lazy="selectin",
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
    over = db.relationship(
        "Over",
        foreign_keys=[over_id],
        back_populates="ball_events",
        lazy="selectin",
    )


    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "sequence_number",
            name="uq_ball_event_innings_sequence",
        ),
        db.Index(
            "ix_ball_events_innings_delivery",
            "innings_id",
            "over_number",
            "ball_in_over",
        ),
        db.CheckConstraint(
            "sequence_number > 0",
            name="ck_ball_event_sequence_positive",
        ),
        db.CheckConstraint(
            "over_number >= 0",
            name="ck_ball_event_over_non_negative",
        ),
        db.CheckConstraint(
            "ball_in_over > 0",
            name="ck_ball_event_ball_in_over_positive",
        ),
        db.CheckConstraint(
            "legal_ball_number IS NULL OR legal_ball_number > 0",
            name="ck_ball_event_legal_ball_positive",
        ),
        db.CheckConstraint(
            "striker_id != non_striker_id",
            name="ck_ball_event_different_batters",
        ),
        db.CheckConstraint(
            "runs_off_bat >= 0",
            name="ck_ball_event_bat_runs_non_negative",
        ),
        db.CheckConstraint(
            "wide_runs >= 0",
            name="ck_ball_event_wides_non_negative",
        ),
        db.CheckConstraint(
            "no_ball_runs >= 0",
            name="ck_ball_event_no_balls_non_negative",
        ),
        db.CheckConstraint(
            "bye_runs >= 0",
            name="ck_ball_event_byes_non_negative",
        ),
        db.CheckConstraint(
            "leg_bye_runs >= 0",
            name="ck_ball_event_leg_byes_non_negative",
        ),
        db.CheckConstraint(
            "penalty_runs >= 0",
            name="ck_ball_event_penalty_runs_non_negative",
        ),
        db.CheckConstraint(
            "total_runs >= 0",
            name="ck_ball_event_total_runs_non_negative",
        ),
        db.CheckConstraint(
            """
            total_runs =
                runs_off_bat +
                wide_runs +
                no_ball_runs +
                bye_runs +
                leg_bye_runs +
                penalty_runs
            """,
            name="ck_ball_event_total_runs_matches_components",
        ),
        db.CheckConstraint(
            "NOT (wide_runs > 0 AND no_ball_runs > 0)",
            name="ck_ball_event_not_wide_and_no_ball",
        ),
        db.CheckConstraint(
            "NOT (is_four AND is_six)",
            name="ck_ball_event_not_four_and_six",
        ),
        db.CheckConstraint(
            "innings_runs_after >= 0",
            name="ck_ball_event_innings_runs_non_negative",
        ),
        db.CheckConstraint(
            "innings_wickets_after >= 0",
            name="ck_ball_event_innings_wickets_non_negative",
        ),
        db.CheckConstraint(
            "striker_runs_after IS NULL OR striker_runs_after >= 0",
            name="ck_ball_event_striker_runs_non_negative",
        ),
        db.CheckConstraint(
            "striker_balls_after IS NULL OR striker_balls_after >= 0",
            name="ck_ball_event_striker_balls_non_negative",
        ),
        db.CheckConstraint(
            "bowler_runs_after IS NULL OR bowler_runs_after >= 0",
            name="ck_ball_event_bowler_runs_non_negative",
        ),
        db.CheckConstraint(
            "bowler_wickets_after IS NULL OR bowler_wickets_after >= 0",
            name="ck_ball_event_bowler_wickets_non_negative",
        ),
        db.CheckConstraint(
            """
            dismissed_player_id IS NULL
            OR dismissed_player_id = striker_id
            OR dismissed_player_id = non_striker_id
            """,
            name="ck_ball_event_dismissed_player_is_batter",
        ),

        db.CheckConstraint(
            """
            is_wicket = 0
            OR dismissed_player_id IS NOT NULL
            """,
            name="ck_ball_event_wicket_has_dismissed_player",
        ),

        db.CheckConstraint(
            """
            is_wicket = 0
            OR dismissal_type_id IS NOT NULL
            """,
            name="ck_ball_event_wicket_has_dismissal_type",
        ),
    )

    @property
    def total_extras(self) -> int:
        return (
            self.wide_runs
            + self.no_ball_runs
            + self.bye_runs
            + self.leg_bye_runs
            + self.penalty_runs
        )

    @property
    def bowler_runs_conceded(self) -> int:
        """
        Runs normally charged to the bowler.

        Byes, leg-byes, and general penalty runs are excluded.
        """

        return self.runs_off_bat + self.wide_runs + self.no_ball_runs

    @property
    def delivery_display(self) -> str:
        return f"{self.over_number}.{self.ball_in_over}"

    @property
    def score_after_delivery(self) -> str:
        return f"{self.innings_runs_after}/{self.innings_wickets_after}"

    def __repr__(self) -> str:
        return (
            f"<BallEvent innings_id={self.innings_id} "
            f"delivery={self.delivery_display} "
            f"runs={self.total_runs} "
            f"wicket={self.is_wicket}>"
        )