"""
app/models/achievement.py — Achievement definitions and user-achievement tracking.
"""
from datetime import datetime, timezone
from app.extensions import db


class Achievement(db.Model):
    """A platform achievement that users can earn."""

    __tablename__ = "achievements"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(50), unique=True, nullable=False, index=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(300), nullable=False)
    icon = db.Column(db.String(10), nullable=False, default="🏅")
    xp_reward = db.Column(db.Integer, default=50, nullable=False)
    category = db.Column(db.String(30), default="general", nullable=False)

    # Relationships
    user_achievements = db.relationship(
        "UserAchievement", back_populates="achievement", lazy="dynamic"
    )

    def __repr__(self) -> str:
        return f"<Achievement {self.code!r}>"


class UserAchievement(db.Model):
    """Records which user earned which achievement."""

    __tablename__ = "user_achievements"
    __table_args__ = (
        db.UniqueConstraint("user_id", "achievement_id", name="uq_user_achievement"),
    )

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    achievement_id = db.Column(
        db.Integer, db.ForeignKey("achievements.id"), nullable=False, index=True
    )
    earned_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    user = db.relationship("User", back_populates="achievements")
    achievement = db.relationship("Achievement", back_populates="user_achievements")

    def __repr__(self) -> str:
        return f"<UserAchievement user={self.user_id} achievement={self.achievement_id}>"
