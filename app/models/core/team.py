from app.extensions import db
from .base import BaseModel


class Team(BaseModel):
    """
    Represents a cricket team managed by a CricPro user.
    """

    __tablename__ = "teams"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_teams_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    name = db.Column(
        db.String(150),
        nullable=False,
        index=True,
    )

    short_name = db.Column(
        db.String(30),
        nullable=False,
    )

    description = db.Column(
        db.Text,
        nullable=True,
    )

    logo_url = db.Column(
        db.String(500),
        nullable=True,
    )

    primary_color = db.Column(
        db.String(20),
        nullable=True,
    )

    secondary_color = db.Column(
        db.String(20),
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

    founded_year = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "name",
            name="uq_teams_user_name",
        ),
        db.UniqueConstraint(
            "user_id",
            "short_name",
            name="uq_teams_user_short_name",
        ),
        db.CheckConstraint(
            """
            founded_year IS NULL
            OR (
                founded_year >= 1700
                AND founded_year <= 2500
            )
            """,
            name="ck_teams_founded_year_range",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Team id={self.id} "
            f"user_id={self.user_id} "
            f"name='{self.name}'>"
        )