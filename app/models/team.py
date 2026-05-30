"""
app/models/team.py — Team and team membership models.
"""
import secrets
from datetime import datetime, timezone
from app.extensions import db


class Team(db.Model):
    """A team of players competing together."""

    __tablename__ = "teams"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False, index=True)
    description = db.Column(db.String(500), default="", nullable=False)
    captain_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    invite_code = db.Column(db.String(16), unique=True, nullable=False, index=True)
    avatar_color = db.Column(db.String(7), default="#00ff41", nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    captain = db.relationship("User", foreign_keys=[captain_id])
    members = db.relationship(
        "TeamMember", back_populates="team", lazy="dynamic", cascade="all, delete-orphan"
    )

    @staticmethod
    def generate_invite_code() -> str:
        return secrets.token_urlsafe(12)[:16]

    @property
    def member_count(self) -> int:
        return self.members.count()

    @property
    def total_score(self) -> int:
        from app.models.user import User
        return (
            db.session.query(db.func.coalesce(db.func.sum(User.score), 0))
            .join(TeamMember, TeamMember.user_id == User.id)
            .filter(TeamMember.team_id == self.id)
            .scalar()
        )

    def __repr__(self) -> str:
        return f"<Team {self.name!r}>"


class TeamMember(db.Model):
    """Membership record linking a user to a team."""

    __tablename__ = "team_members"
    __table_args__ = (
        db.UniqueConstraint("user_id", name="uq_user_team"),  # one team per user
    )

    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey("teams.id"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    joined_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    team = db.relationship("Team", back_populates="members")
    user = db.relationship("User", back_populates="team_memberships")

    def __repr__(self) -> str:
        return f"<TeamMember user={self.user_id} team={self.team_id}>"
