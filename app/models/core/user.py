from flask_login import UserMixin
from werkzeug.security import (
    check_password_hash,
    generate_password_hash,
)

from app.extensions import db
from .base import BaseModel


class User(UserMixin, BaseModel):
    """
    Represents an authenticated CricPro user.
    """

    __tablename__ = "users"

    username = db.Column(
        db.String(50),
        nullable=False,
        unique=True,
        index=True,
    )

    email = db.Column(
        db.String(255),
        nullable=False,
        unique=True,
        index=True,
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False,
    )

    first_name = db.Column(
        db.String(100),
        nullable=False,
    )

    last_name = db.Column(
        db.String(100),
        nullable=True,
    )

    role = db.Column(
        db.String(30),
        nullable=False,
        default="USER",
        index=True,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    is_verified = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    last_login_at = db.Column(
        db.DateTime,
        nullable=True,
    )

    # ------------------------------------------------------------------
    # ORM relationships
    # ------------------------------------------------------------------

    players = db.relationship(
        "Player",
        back_populates="user",
        lazy="selectin",
    )

    teams = db.relationship(
        "Team",
        back_populates="user",
        lazy="selectin",
    )

    grounds = db.relationship(
        "Ground",
        back_populates="user",
        lazy="selectin",
    )

    tournaments = db.relationship(
        "Tournament",
        back_populates="user",
        lazy="selectin",
    )

    created_match_formats = db.relationship(
        "MatchFormat",
        foreign_keys="MatchFormat.created_by_user_id",
        back_populates="created_by_user",
        lazy="selectin",
    )

    matches = db.relationship(
        "CricketMatch",
        foreign_keys="CricketMatch.user_id",
        back_populates="user",
        lazy="selectin",
    )

    match_official_assignments = db.relationship(
        "MatchOfficial",
        foreign_keys="MatchOfficial.user_id",
        back_populates="user",
        lazy="selectin",
        passive_deletes=True,
    )

    activity_logs = db.relationship(
        "ActivityLog",
        foreign_keys="ActivityLog.user_id",
        back_populates="user",
        lazy="selectin",
        passive_deletes=True,
    )

    __table_args__ = (
        db.CheckConstraint(
            "role IN ('ADMIN', 'USER', 'SCORER')",
            name="ck_users_valid_role",
        ),
    )

    @property
    def full_name(self) -> str:
        if self.last_name:
            return f"{self.first_name} {self.last_name}"

        return self.first_name

    @property
    def is_admin(self) -> bool:
        return self.role == "ADMIN"

    @property
    def is_scorer(self) -> bool:
        return self.role in {
            "ADMIN",
            "SCORER",
        }

    def set_password(
        self,
        password: str,
    ) -> None:
        if not password:
            raise ValueError(
                "Password cannot be empty."
            )

        self.password_hash = generate_password_hash(
            password
        )

    def check_password(
        self,
        password: str,
    ) -> bool:
        if not password or not self.password_hash:
            return False

        return check_password_hash(
            self.password_hash,
            password,
        )

    def __repr__(self) -> str:
        return (
            f"<User id={self.id} "
            f"username='{self.username}'>"
        )