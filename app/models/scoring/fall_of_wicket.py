from app.extensions import db
from app.models.core import BaseModel


class FallOfWicket(BaseModel):
    """
    Stores the score and delivery position at which a wicket fell.
    """

    __tablename__ = "fall_of_wickets"

    innings_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "innings.id",
        name="fk_fall_of_wickets_innings_id",
        ondelete="CASCADE",
    ),
    nullable=False,
    index=True,
)

    wicket_number = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    dismissed_player_id = db.Column(
    db.Integer,
    db.ForeignKey(
        "players.id",
        name="fk_fall_of_wickets_dismissed_player_id",
        ondelete="RESTRICT",
    ),
    nullable=False,
    index=True,
)

    dismissal_type_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "dismissal_types.id",
            name="fk_fall_of_wickets_dismissal_type_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    team_runs = db.Column(
        db.Integer,
        nullable=False,
    )

    legal_ball_number = db.Column(
        db.Integer,
        nullable=False,
    )

    over_number = db.Column(
        db.Integer,
        nullable=False,
    )

    ball_in_over = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    ball_event_sequence = db.Column(
        db.Integer,
        nullable=True,
    )

    dismissal_text = db.Column(
        db.String(255),
        nullable=True,
    )

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="fall_of_wickets",
        lazy="selectin",
)

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "wicket_number",
            name="uq_fall_of_wicket_innings_number",
        ),
        db.CheckConstraint(
            "wicket_number > 0",
            name="ck_fow_wicket_number_positive",
        ),
        db.CheckConstraint(
            "team_runs >= 0",
            name="ck_fow_team_runs_non_negative",
        ),
        db.CheckConstraint(
            "legal_ball_number >= 0",
            name="ck_fow_legal_ball_non_negative",
        ),
        db.CheckConstraint(
            "over_number >= 0",
            name="ck_fow_over_number_non_negative",
        ),
        db.CheckConstraint(
            "ball_in_over > 0",
            name="ck_fow_ball_in_over_positive",
        ),
    )

    @property
    def score_display(self) -> str:
        return f"{self.team_runs}-{self.wicket_number}"

    @property
    def over_display(self) -> str:
        return f"{self.over_number}.{self.ball_in_over}"

    def __repr__(self) -> str:
        return (
            f"<FallOfWicket innings_id={self.innings_id} "
            f"score={self.score_display} "
            f"over={self.over_display}>"
        )