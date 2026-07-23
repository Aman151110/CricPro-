from app.extensions import db
from app.models.base import BaseModel

class User(BaseModel):

    __tablename__ = "users"

    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )

    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    full_name = db.Column(
        db.String(120)
    )

    role = db.Column(
        db.String(20),
        default="ADMIN"
    )

    is_active = db.Column(
        db.Boolean,
        default=True
    )