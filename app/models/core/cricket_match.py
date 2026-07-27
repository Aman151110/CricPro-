from app.extensions import db
from .base import BaseModel


class CricketMatch(BaseModel):
    """
    Represents one cricket match.

    The Python class is CricketMatch, while the existing database
    table remains named 'matches'.
    """

    __tablename__ = "matches"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_matches_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    tournament_edition_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_editions.id",
            name="fk_matches_tournament_edition_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    match_format_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "match_formats.id",
            name="fk_matches_match_format_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    ground_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "grounds.id",
            name="fk_matches_ground_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    match_status_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "match_statuses.id",
            name="fk_matches_match_status_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    match_result_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "match_results.id",
            name="fk_matches_match_result_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    toss_decision_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "toss_decisions.id",
            name="fk_matches_toss_decision_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    team_one_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_matches_team_one_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    team_two_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_matches_team_two_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    toss_winner_team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_matches_toss_winner_team_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    winner_team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_matches_winner_team_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    title = db.Column(
        db.String(200),
        nullable=True,
    )

    match_number = db.Column(
        db.String(50),
        nullable=True,
        index=True,
    )

    scheduled_start_at = db.Column(
        db.DateTime,
        nullable=True,
        index=True,
    )

    actual_start_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    completed_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    players_per_team = db.Column(
        db.SmallInteger,
        nullable=False,
        default=11,
    )

    overs_per_innings_override = db.Column(
        db.Integer,
        nullable=True,
    )

    balls_per_over_override = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    win_margin_runs = db.Column(
        db.Integer,
        nullable=True,
    )

    win_margin_wickets = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    is_dls_applied = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    revised_target_runs = db.Column(
        db.Integer,
        nullable=True,
    )

    revised_overs = db.Column(
        db.Numeric(6, 2),
        nullable=True,
    )

    result_summary = db.Column(
        db.String(255),
        nullable=True,
    )

    notes = db.Column(
        db.Text,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="matches",
        lazy="selectin",
    )

    tournament_edition = db.relationship(
        "TournamentEdition",
        foreign_keys=[tournament_edition_id],
        back_populates="matches",
        lazy="selectin",
    )

    match_format = db.relationship(
        "MatchFormat",
        foreign_keys=[match_format_id],
        back_populates="matches",
        lazy="selectin",
    )

    ground = db.relationship(
        "Ground",
        foreign_keys=[ground_id],
        back_populates="matches",
        lazy="selectin",
    )

    match_status = db.relationship(
        "MatchStatus",
        foreign_keys=[match_status_id],
        back_populates="matches",
        lazy="selectin",
    )

    match_result = db.relationship(
        "MatchResult",
        foreign_keys=[match_result_id],
        back_populates="matches",
        lazy="selectin",
    )

    toss_decision = db.relationship(
        "TossDecision",
        foreign_keys=[toss_decision_id],
        back_populates="matches",
        lazy="selectin",
    )

    team_one = db.relationship(
        "Team",
        foreign_keys=[team_one_id],
        back_populates="matches_as_team_one",
        lazy="selectin",
    )

    team_two = db.relationship(
        "Team",
        foreign_keys=[team_two_id],
        back_populates="matches_as_team_two",
        lazy="selectin",
    )

    toss_winner_team = db.relationship(
        "Team",
        foreign_keys=[toss_winner_team_id],
        back_populates="toss_won_matches",
        lazy="selectin",
    )

    winner_team = db.relationship(
        "Team",
        foreign_keys=[winner_team_id],
        back_populates="won_matches",
        lazy="selectin",
    )

    officials = db.relationship(
        "MatchOfficial",
        foreign_keys="MatchOfficial.cricket_match_id",
        back_populates="cricket_match",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    awards = db.relationship(
        "MatchAward",
        foreign_keys="MatchAward.cricket_match_id",
        back_populates="cricket_match",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    playing_xi_entries = db.relationship(
        "PlayingXI",
        foreign_keys="PlayingXI.cricket_match_id",
        back_populates="cricket_match",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
    )

    innings = db.relationship(
        "Innings",
        foreign_keys="Innings.cricket_match_id",
        back_populates="cricket_match",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
)

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_edition_id",
            "match_number",
            name="uq_matches_edition_match_number",
        ),
        db.CheckConstraint(
            "team_one_id != team_two_id",
            name="ck_matches_different_teams",
        ),
        db.CheckConstraint(
            """
            toss_winner_team_id IS NULL
            OR toss_winner_team_id = team_one_id
            OR toss_winner_team_id = team_two_id
            """,
            name="ck_matches_toss_winner_is_participant",
        ),
        db.CheckConstraint(
            """
            winner_team_id IS NULL
            OR winner_team_id = team_one_id
            OR winner_team_id = team_two_id
            """,
            name="ck_matches_winner_is_participant",
        ),
        db.CheckConstraint(
            "players_per_team >= 3",
            name="ck_matches_minimum_players",
        ),
        db.CheckConstraint(
            """
            overs_per_innings_override IS NULL
            OR overs_per_innings_override > 0
            """,
            name="ck_matches_overs_override_positive",
        ),
        db.CheckConstraint(
            """
            balls_per_over_override IS NULL
            OR balls_per_over_override > 0
            """,
            name="ck_matches_balls_override_positive",
        ),
        db.CheckConstraint(
            """
            win_margin_runs IS NULL
            OR win_margin_runs >= 0
            """,
            name="ck_matches_run_margin_non_negative",
        ),
        db.CheckConstraint(
            """
            win_margin_wickets IS NULL
            OR win_margin_wickets >= 0
            """,
            name="ck_matches_wicket_margin_non_negative",
        ),
        db.CheckConstraint(
            """
            revised_target_runs IS NULL
            OR revised_target_runs > 0
            """,
            name="ck_matches_revised_target_positive",
        ),
        db.CheckConstraint(
            """
            revised_overs IS NULL
            OR revised_overs > 0
            """,
            name="ck_matches_revised_overs_positive",
        ),
        db.CheckConstraint(
            """
            actual_start_at IS NULL
            OR completed_at IS NULL
            OR completed_at >= actual_start_at
            """,
            name="ck_matches_valid_completion_time",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<CricketMatch id={self.id} "
            f"team_one_id={self.team_one_id} "
            f"team_two_id={self.team_two_id}>"
        )