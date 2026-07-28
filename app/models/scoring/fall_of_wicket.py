from app.extensions import db
from app.models.core import BaseModel


class FallOfWicket(BaseModel):
    """
    Stores the fall of a wicket during an innings.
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

    wicket_number = db.Column(
        db.SmallInteger,
        nullable=False,
    )

    runs_at_fall = db.Column(
        db.Integer,
        nullable=False,
    )

    legal_balls_at_fall = db.Column(
        db.Integer,
        nullable=False,
    )

    dismissal_text = db.Column(
        db.String(255),
        nullable=True,
    )

    occurred_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    innings = db.relationship(
        "Innings",
        foreign_keys=[innings_id],
        back_populates="fall_of_wickets",
        lazy="selectin",
    )

    dismissed_player = db.relationship(
        "Player",
        foreign_keys=[dismissed_player_id],
        back_populates="fall_of_wicket_entries",
        lazy="selectin",
    )

    dismissal_type = db.relationship(
        "DismissalType",
        foreign_keys=[dismissal_type_id],
        back_populates="fall_of_wickets",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "innings_id",
            "wicket_number",
            name="uq_fall_of_wickets_innings_wicket_number",
        ),
        db.UniqueConstraint(
            "innings_id",
            "dismissed_player_id",
            name="uq_fall_of_wickets_innings_player",
        ),
        db.CheckConstraint(
            "wicket_number > 0",
            name="ck_fall_of_wickets_number_positive",
        ),
        db.CheckConstraint(
            "runs_at_fall >= 0",
            name="ck_fall_of_wickets_runs_non_negative",
        ),
        db.CheckConstraint(
            "legal_balls_at_fall >= 0",
            name="ck_fall_of_wickets_balls_non_negative",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<FallOfWicket innings_id={self.innings_id} "
            f"wicket_number={self.wicket_number} "
            f"player_id={self.dismissed_player_id} "
            f"score={self.runs_at_fall}>"
        )