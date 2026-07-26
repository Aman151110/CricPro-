from app.extensions import db
from app.models.core import BaseModel


class EditionTeamStatistics(BaseModel):
    """
    Stores a team's performance and standings data for one
    TournamentEdition.

    Points, net run rate, and match totals must be recalculated from
    completed matches. Users must not edit these values manually.
    """

    __tablename__ = "edition_team_statistics"

    tournament_edition_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "tournament_editions.id",
        name="fk_edition_team_statistics_tournament_edition_id",
        ondelete="CASCADE",
    ),
    nullable=False,
    index=True,
)

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_edition_team_statistics_team_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    matches_played = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    matches_won = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    matches_lost = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    matches_tied = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    no_results = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    matches_abandoned = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    points = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    bonus_points = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0,
    )

    net_run_rate = db.Column(
        db.Numeric(10, 4),
        nullable=False,
        default=0,
    )

    runs_scored = db.Column(
        db.BigInteger,
        nullable=False,
        default=0,
    )

    legal_balls_faced = db.Column(
        db.BigInteger,
        nullable=False,
        default=0,
    )

    runs_conceded = db.Column(
        db.BigInteger,
        nullable=False,
        default=0,
    )

    legal_balls_bowled = db.Column(
        db.BigInteger,
        nullable=False,
        default=0,
    )

    wickets_lost = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    wickets_taken = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    highest_team_score = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    lowest_completed_team_score = db.Column(
        db.Integer,
        nullable=True,
    )

    successful_run_chases = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    successful_defences = db.Column(
        db.Integer,
        nullable=False,
        default=0,
    )

    league_position = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    is_qualified = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_champion = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    is_runner_up = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_edition_id",
            "team_id",
            name="uq_edition_team_statistics",
        ),
        db.CheckConstraint(
            "matches_played >= 0",
            name="ck_edition_team_matches_non_negative",
        ),
        db.CheckConstraint(
            "matches_won >= 0",
            name="ck_edition_team_wins_non_negative",
        ),
        db.CheckConstraint(
            "matches_lost >= 0",
            name="ck_edition_team_losses_non_negative",
        ),
        db.CheckConstraint(
            "matches_tied >= 0",
            name="ck_edition_team_ties_non_negative",
        ),
        db.CheckConstraint(
            "no_results >= 0",
            name="ck_edition_team_no_results_non_negative",
        ),
        db.CheckConstraint(
            "matches_abandoned >= 0",
            name="ck_edition_team_abandoned_non_negative",
        ),
        db.CheckConstraint(
            "points >= 0",
            name="ck_edition_team_points_non_negative",
        ),
        db.CheckConstraint(
            "bonus_points >= 0",
            name="ck_edition_team_bonus_points_non_negative",
        ),
        db.CheckConstraint(
            "runs_scored >= 0",
            name="ck_edition_team_runs_scored_non_negative",
        ),
        db.CheckConstraint(
            "legal_balls_faced >= 0",
            name="ck_edition_team_balls_faced_non_negative",
        ),
        db.CheckConstraint(
            "runs_conceded >= 0",
            name="ck_edition_team_runs_conceded_non_negative",
        ),
        db.CheckConstraint(
            "legal_balls_bowled >= 0",
            name="ck_edition_team_balls_bowled_non_negative",
        ),
        db.CheckConstraint(
            "wickets_lost >= 0",
            name="ck_edition_team_wickets_lost_non_negative",
        ),
        db.CheckConstraint(
            "wickets_taken >= 0",
            name="ck_edition_team_wickets_taken_non_negative",
        ),
        db.CheckConstraint(
            "highest_team_score >= 0",
            name="ck_edition_team_highest_score_non_negative",
        ),
        db.CheckConstraint(
            """
            lowest_completed_team_score IS NULL
            OR lowest_completed_team_score >= 0
            """,
            name="ck_edition_team_lowest_score_non_negative",
        ),
        db.CheckConstraint(
            "successful_run_chases >= 0",
            name="ck_edition_team_chases_non_negative",
        ),
        db.CheckConstraint(
            "successful_defences >= 0",
            name="ck_edition_team_defences_non_negative",
        ),
        db.CheckConstraint(
            "league_position IS NULL OR league_position > 0",
            name="ck_edition_team_position_positive",
        ),
        db.CheckConstraint(
            "NOT (is_champion AND is_runner_up)",
            name="ck_edition_team_not_champion_and_runner_up",
        ),
    )

    @property
    def win_percentage(self) -> float:
        if self.matches_played == 0:
            return 0.0

        return round(
            (self.matches_won / self.matches_played) * 100,
            2,
        )

    @property
    def loss_percentage(self) -> float:
        if self.matches_played == 0:
            return 0.0

        return round(
            (self.matches_lost / self.matches_played) * 100,
            2,
        )

    @property
    def total_points(self) -> float:
        return float(self.points + self.bonus_points)

    def __repr__(self) -> str:
        return (
            f"<EditionTeamStatistics "
            f"edition_id={self.tournament_edition_id} "
            f"team_id={self.team_id} "
            f"points={self.total_points}>"
        )