from app.extensions import db
from .base import BaseModel


class Ground(BaseModel):
    """
    Represents a cricket ground or venue.
    """

    __tablename__ = "grounds"

    user_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "users.id",
            name="fk_grounds_user_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    ground_type_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "ground_types.id",
            name="fk_grounds_ground_type_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    pitch_type_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "pitch_types.id",
            name="fk_grounds_pitch_type_id",
            ondelete="RESTRICT",
        ),
        nullable=True,
        index=True,
    )

    name = db.Column(
        db.String(150),
        nullable=False,
        index=True,
    )

    short_name = db.Column(
        db.String(50),
        nullable=True,
    )

    address = db.Column(
        db.Text,
        nullable=True,
    )

    city = db.Column(
        db.String(100),
        nullable=False,
    )

    state = db.Column(
        db.String(100),
        nullable=True,
    )

    country = db.Column(
        db.String(100),
        nullable=False,
    )

    postal_code = db.Column(
        db.String(20),
        nullable=True,
    )

    timezone = db.Column(
        db.String(100),
        nullable=True,
    )

    latitude = db.Column(
        db.Numeric(9, 6),
        nullable=True,
    )

    longitude = db.Column(
        db.Numeric(9, 6),
        nullable=True,
    )

    capacity = db.Column(
        db.Integer,
        nullable=True,
    )

    straight_boundary_m = db.Column(
        db.Numeric(6, 2),
        nullable=True,
    )

    square_boundary_m = db.Column(
        db.Numeric(6, 2),
        nullable=True,
    )

    has_floodlights = db.Column(
        db.Boolean,
        nullable=False,
        default=False,
    )

    pavilion_end_name = db.Column(
        db.String(100),
        nullable=True,
    )

    opposite_end_name = db.Column(
        db.String(100),
        nullable=True,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    user = db.relationship(
        "User",
        foreign_keys=[user_id],
        back_populates="grounds",
        lazy="selectin",
    )

    ground_type = db.relationship(
        "GroundType",
        foreign_keys=[ground_type_id],
        back_populates="grounds",
        lazy="selectin",
    )

    pitch_type = db.relationship(
        "PitchType",
        foreign_keys=[pitch_type_id],
        back_populates="grounds",
        lazy="selectin",
    )

    matches = db.relationship(
        "CricketMatch",
        foreign_keys="CricketMatch.ground_id",
        back_populates="ground",
        lazy="selectin",
        passive_deletes=True,
    )

    __table_args__ = (
        db.UniqueConstraint(
            "user_id",
            "name",
            "city",
            name="uq_grounds_user_name_city",
        ),
        db.CheckConstraint(
            "capacity IS NULL OR capacity >= 0",
            name="ck_grounds_capacity_non_negative",
        ),
        db.CheckConstraint(
            """
            latitude IS NULL
            OR (
                latitude >= -90
                AND latitude <= 90
            )
            """,
            name="ck_grounds_latitude_range",
        ),
        db.CheckConstraint(
            """
            longitude IS NULL
            OR (
                longitude >= -180
                AND longitude <= 180
            )
            """,
            name="ck_grounds_longitude_range",
        ),
        db.CheckConstraint(
            """
            straight_boundary_m IS NULL
            OR straight_boundary_m > 0
            """,
            name="ck_grounds_straight_boundary_positive",
        ),
        db.CheckConstraint(
            """
            square_boundary_m IS NULL
            OR square_boundary_m > 0
            """,
            name="ck_grounds_square_boundary_positive",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<Ground id={self.id} "
            f"name='{self.name}' city='{self.city}'>"
        )