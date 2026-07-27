from app.extensions import db
from app.models.core import BaseModel


class TournamentGroupTeam(BaseModel):
    """
    Assigns a registered team to a group within a tournament stage.
    """

    __tablename__ = "tournament_group_teams"

    tournament_group_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "tournament_groups.id",
            name="fk_tournament_group_teams_tournament_group_id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    team_id = db.Column(
        db.Integer,
        db.ForeignKey(
            "teams.id",
            name="fk_tournament_group_teams_team_id",
            ondelete="RESTRICT",
        ),
        nullable=False,
        index=True,
    )

    seed_number = db.Column(
        db.SmallInteger,
        nullable=True,
    )

    display_order = db.Column(
        db.SmallInteger,
        nullable=False,
        default=0,
    )

    is_active = db.Column(
        db.Boolean,
        nullable=False,
        default=True,
    )

    # ---------------------------------------------------------------
    # ORM relationships
    # ---------------------------------------------------------------

    tournament_group = db.relationship(
        "TournamentGroup",
        foreign_keys=[tournament_group_id],
        back_populates="team_assignments",
        lazy="selectin",
    )

    team = db.relationship(
        "Team",
        foreign_keys=[team_id],
        back_populates="tournament_group_assignments",
        lazy="selectin",
    )

    __table_args__ = (
        db.UniqueConstraint(
            "tournament_group_id",
            "team_id",
            name="uq_tournament_group_team",
        ),
        db.UniqueConstraint(
            "tournament_group_id",
            "seed_number",
            name="uq_tournament_group_seed",
        ),
        db.CheckConstraint(
            "seed_number IS NULL OR seed_number > 0",
            name="ck_tournament_group_seed_positive",
        ),
        db.CheckConstraint(
            "display_order >= 0",
            name="ck_tournament_group_team_order_non_negative",
        ),
    )

    def __repr__(self) -> str:
        return (
            f"<TournamentGroupTeam "
            f"group_id={self.tournament_group_id} "
            f"team_id={self.team_id}>"
        )