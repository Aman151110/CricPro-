from app.extensions import db
from app.models.reference import ReferenceBase


class PlayerRole(ReferenceBase):
    __tablename__ = "player_roles"

    players = db.relationship(
        "Player",
        foreign_keys="Player.player_role_id",
        back_populates="player_role",
        lazy="selectin",
    )

    team_memberships = db.relationship(
        "TeamPlayer",
        foreign_keys="TeamPlayer.player_role_id",
        back_populates="player_role",
        lazy="selectin",
    )