from app.extensions import db
from app.models.core import BaseModel


class MatchOfficial(BaseModel):
    """
    Represents an official assigned to a cricket match.

    The official may be a CricPro user or an external person.
    """

    __tablename__ = "match_officials"

    cricket_match_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "matches.id",
            name="fk_match_officials_cricket_match_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_match_officials_user_id",
            ondelete="SET NULL",
        ),
        nullable=True,
        index=True,
    )

    official_role = db.Column(
        db.String(40),
        nullable=False,
        index=True,
    )

    official_name = db.Column(
        db.String(150),
        nullable=False,
    )

    email = db.Column(
        db.String(255),
        nullable=True,
    )

    phone = db.Column(
        db.String(20),
        nullable=True,
    )

    organization = db.Column(
        db.String(150),
        nullable=True,
    )

    is_primary = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    assignment_status = db.Column(
        db.String(30),
        nullable=False,
        default="ASSIGNED",
        index=True,
    )

    assigned_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    confirmed_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    notes = db.Column(
        db.Text,
        nullable=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    cricket_match = db.relationship(
        "CricketMatch",
        foreign_keys=[cricket_match_id],
        back_populates="officials",
        lazy="selectin",
    )

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="match_official_assignments",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "cricket_match_id",
            "official_role",
            "official_name",
            name="uq_match_officials_match_role_name",
        ),
        db.CheckConstraint(
            """
            official_role IN (
                'ON_FIELD_UMPIRE',
                'THIRD_UMPIRE',
                'FOURTH_UMPIRE',
                'MATCH_REFEREE',
                'SCORER',
                'ASSISTANT_SCORER',
                'COMMENTATOR'
            )
            """,
            name="ck_match_officials_valid_role",
        ),
        db.CheckConstraint(
            """
            assignment_status IN (
                'ASSIGNED',
                'CONFIRMED',
                'DECLINED',
                'REPLACED',
                'COMPLETED'
            )
            """,
            name="ck_match_officials_valid_status",
        ),
        db.CheckConstraint(
            """
            assigned_at IS NULL
            OR confirmed_at IS NULL
            OR confirmed_at >= assigned_at
            """,
            name="ck_match_officials_valid_confirmation_time",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<MatchOfficial "
            f"match_id={self.cricket_match_id} "
            f"name='{self.official_name}' "
            f"role='{self.official_role}'>"
        )