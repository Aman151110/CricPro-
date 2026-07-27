from app.extensions import db
from app.models.core import BaseModel


class Innings(BaseModel):
    """
    Represents one batting innings in a cricket match.

    CricPro supports official and custom match formats, including matches
    with a minimum of three players per team and custom over limits.
    """

    __tablename__ = "innings"

    # ---------------------------------------------------------------
    # Foreign keys
    # ---------------------------------------------------------------

    cricket_match_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "matches.id",
            name="fk_innings_cricket_match_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    batting_team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_innings_batting_team_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    bowling_team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_innings_bowling_team_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    # ---------------------------------------------------------------
    # Innings identification
    # ---------------------------------------------------------------

    innings_number = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    is_super_over = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    # ---------------------------------------------------------------
    # Target information
    # ---------------------------------------------------------------

    target_runs = db.Column(
        db.Integer,
        nullable=True,
    )

    target_legal_balls = db.Column(
        db.Integer,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # Score summary
    # ---------------------------------------------------------------

    total_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    batter_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    extra_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    wickets_lost = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    legal_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    total_deliveries = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    # ---------------------------------------------------------------
    # Extras summary
    # ---------------------------------------------------------------

    wides = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    no_balls = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    byes = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    leg_byes = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    penalty_runs = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    # ---------------------------------------------------------------
    # Innings state
    # ---------------------------------------------------------------

    is_all_out = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_declared = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_forfeited = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_completed = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    started_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    completed_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    notes = db.Column(
        db.Text,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # Parent relationships
    # ---------------------------------------------------------------

    cricket_match = db.relationship(
        "CricketMatch",
        foreign_keys=[cricket_match_id],
        back_populates="innings",
        lazy="selectin",
    )

    batting_team = db.relationship(
        "Team",
        foreign_keys=[batting_team_id],
        back_populates="innings_as_batting_team",
        lazy="selectin",
    )

    bowling_team = db.relationship(
        "Team",
        foreign_keys=[bowling_team_id],
        back_populates="innings_as_bowling_team",
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Over and delivery relationships
    # ---------------------------------------------------------------

    overs = db.relationship(
        "Over",
        foreign_keys="Over.innings_id",
        back_populates="innings",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    ball_events = db.relationship(
        "BallEvent",
        foreign_keys="BallEvent.innings_id",
        back_populates="innings",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Scorecard relationships
    # ---------------------------------------------------------------

    batting_scorecards = db.relationship(
        "BattingInnings",
        foreign_keys="BattingInnings.innings_id",
        back_populates="innings",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    bowling_scorecards = db.relationship(
        "BowlingInnings",
        foreign_keys="BowlingInnings.innings_id",
        back_populates="innings",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    fielding_scorecards = db.relationship(
        "FieldingInnings",
        foreign_keys="FieldingInnings.innings_id",
        back_populates="innings",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Partnership and wicket relationships
    # ---------------------------------------------------------------

    partnerships = db.relationship(
        "Partnership",
        foreign_keys="Partnership.innings_id",
        back_populates="innings",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    fall_of_wickets = db.relationship(
        "FallOfWicket",
        foreign_keys="FallOfWicket.innings_id",
        back_populates="innings",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    # ---------------------------------------------------------------
    # Constraints and indexes
    # ---------------------------------------------------------------

    __table_args__ = (
        db.UniqueConstraint(
            "cricket_match_id",
            "innings_number",
            name="uq_innings_match_number",
        ),
        db.Index(
            "ix_innings_match_batting_team",
            "cricket_match_id",
            "batting_team_id",
        ),
        db.CheckConstraint(
            "batting_team_id != bowling_team_id",
            name="ck_innings_different_teams",
        ),
        db.CheckConstraint(
            "innings_number > 0",
            name="ck_innings_number_positive",
        ),
        db.CheckConstraint(
            "target_runs IS NULL OR target_runs > 0",
            name="ck_innings_target_runs_positive",
        ),
        db.CheckConstraint(
            """
            target_legal_balls IS NULL
            OR target_legal_balls > 0
            """,
            name="ck_innings_target_balls_positive",
        ),
        db.CheckConstraint(
            "total_runs >= 0",
            name="ck_innings_total_runs_non_negative",
        ),
        db.CheckConstraint(
            "batter_runs >= 0",
            name="ck_innings_batter_runs_non_negative",
        ),
        db.CheckConstraint(
            "extra_runs >= 0",
            name="ck_innings_extra_runs_non_negative",
        ),
        db.CheckConstraint(
            "total_runs = batter_runs + extra_runs",
            name="ck_innings_total_runs_consistent",
        ),
        db.CheckConstraint(
            "wickets_lost >= 0",
            name="ck_innings_wickets_non_negative",
        ),
        db.CheckConstraint(
            "legal_balls >= 0",
            name="ck_innings_legal_balls_non_negative",
        ),
        db.CheckConstraint(
            "total_deliveries >= 0",
            name="ck_innings_deliveries_non_negative",
        ),
        db.CheckConstraint(
            "legal_balls <= total_deliveries",
            name="ck_innings_legal_balls_not_above_deliveries",
        ),
        db.CheckConstraint(
            "wides >= 0",
            name="ck_innings_wides_non_negative",
        ),
        db.CheckConstraint(
            "no_balls >= 0",
            name="ck_innings_no_balls_non_negative",
        ),
        db.CheckConstraint(
            "byes >= 0",
            name="ck_innings_byes_non_negative",
        ),
        db.CheckConstraint(
            "leg_byes >= 0",
            name="ck_innings_leg_byes_non_negative",
        ),
        db.CheckConstraint(
            "penalty_runs >= 0",
            name="ck_innings_penalty_runs_non_negative",
        ),
        db.CheckConstraint(
            """
            extra_runs
            = wides
            + no_balls
            + byes
            + leg_byes
            + penalty_runs
            """,
            name="ck_innings_extras_consistent",
        ),
        db.CheckConstraint(
            """
            NOT (
                is_declared = 1
                AND is_forfeited = 1
            )
            """,
            name="ck_innings_not_declared_and_forfeited",
        ),
        db.CheckConstraint(
            """
            started_at IS NULL
            OR completed_at IS NULL
            OR completed_at >= started_at
            """,
            name="ck_innings_valid_times",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Innings id={self.id} "
            f"match_id={self.cricket_match_id} "
            f"number={self.innings_number} "
            f"batting_team_id={self.batting_team_id} "
            f"score={self.total_runs}/{self.wickets_lost}>"
        )