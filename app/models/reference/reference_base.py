from app.extensions import db
from app.models.core import BaseModel


class ReferenceBase(BaseModel):
    """
    Abstract base class for all reference/master data models.
    """

    __abstract__ = True

    code = db.Column(
        db.String(30),
        unique=True,
        nullable=False,
        index=True
    )

    name = db.Column(
        db.String(100),
        nullable=False,
        index=True
    )

    short_name = db.Column(
        db.String(30)
    )

    description = db.Column(
        db.Text
    )

    color = db.Column(
        db.String(20)
    )

    icon = db.Column(
        db.String(100)
    )

    display_order = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True
    )

    def __repr__(self):
        return f"<{self.__class__.__name__}(name='{self.name}')>"