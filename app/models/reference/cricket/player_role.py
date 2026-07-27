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

    tournament_squad_memberships = db.relationship(
        "TournamentSquadPlayer",
        foreign_keys="TournamentSquadPlayer.player_role_id",
        back_populates="player_role",
        lazy="selectin",
    )

    playing_xi_entries = db.relationship(
        "PlayingXI",
        foreign_keys="PlayingXI.player_role_id",
        back_populates="player_role",
        lazy="selectin",
    )