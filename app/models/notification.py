"""
app/models/notification.py — User notification system.
"""
from datetime import datetime, timezone
from app.extensions import db


class Notification(db.Model):
    """A notification for a user (solve, achievement, rank up, etc.)."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    type = db.Column(db.String(30), nullable=False)  # solve, achievement, rank_up, first_blood, team
    title = db.Column(db.String(100), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    icon = db.Column(db.String(10), default="🔔")
    link = db.Column(db.String(300), nullable=True)
    read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    user = db.relationship("User", back_populates="notifications")

    @classmethod
    def create(cls, user_id: int, type: str, title: str, message: str,
               icon: str = "🔔", link: str = None) -> "Notification":
        """Create and add a notification to the session."""
        notif = cls(
            user_id=user_id,
            type=type,
            title=title,
            message=message,
            icon=icon,
            link=link,
        )
        db.session.add(notif)
        return notif

    def __repr__(self) -> str:
        return f"<Notification {self.type!r} user={self.user_id}>"
