"""
app/models/user.py — Complete User model with role-based access,
score tracking, login security, and Flask-Login integration.
"""
import re
from datetime import datetime, timezone
from flask_login import UserMixin
from app.extensions import db, bcrypt


class User(UserMixin, db.Model):
    """Platform user with full authentication, scoring, and gamification support."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(32), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    # Role: 'user', 'moderator', 'admin'
    role = db.Column(db.String(20), nullable=False, default="user")

    # Scoring
    score = db.Column(db.Integer, default=0, nullable=False)
    first_solve_timestamp = db.Column(db.DateTime, nullable=True)

    # Gamification
    xp = db.Column(db.Integer, default=0, nullable=False)
    level = db.Column(db.Integer, default=1, nullable=False)
    streak_days = db.Column(db.Integer, default=0, nullable=False)
    last_active = db.Column(db.DateTime, nullable=True)
    bio = db.Column(db.String(500), default="", nullable=False)

    # Account status
    email_verified = db.Column(db.Boolean, default=False)
    banned = db.Column(db.Boolean, default=False)
    onboarded = db.Column(db.Boolean, default=False)

    # Security: track failed logins
    failed_login_attempts = db.Column(db.Integer, default=0)
    last_failed_login = db.Column(db.DateTime, nullable=True)

    # API token
    api_token = db.Column(db.String(64), unique=True, nullable=True, index=True)

    # Timestamps
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Relationships
    submissions = db.relationship(
        "Submission", back_populates="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    hint_unlocks = db.relationship(
        "HintUnlock", back_populates="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    audit_logs = db.relationship(
        "AuditLog", back_populates="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    achievements = db.relationship(
        "UserAchievement", back_populates="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    notifications = db.relationship(
        "Notification", back_populates="user", lazy="dynamic", cascade="all, delete-orphan"
    )
    team_memberships = db.relationship(
        "TeamMember", back_populates="user", lazy="dynamic", cascade="all, delete-orphan"
    )

    # ------------------------------------------------------------------ #
    # Password management                                                  #
    # ------------------------------------------------------------------ #

    def set_password(self, password: str) -> None:
        """Hash and store password using bcrypt (14 rounds)."""
        self.password_hash = bcrypt.generate_password_hash(
            password, rounds=14
        ).decode("utf-8")

    def check_password(self, password: str) -> bool:
        """Timing-safe password verification."""
        return bcrypt.check_password_hash(self.password_hash, password)

    # ------------------------------------------------------------------ #
    # Role helpers                                                         #
    # ------------------------------------------------------------------ #

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"

    @property
    def is_moderator(self) -> bool:
        return self.role in ("admin", "moderator")

    def promote_to_admin(self) -> None:
        self.role = "admin"

    # ------------------------------------------------------------------ #
    # Score helpers                                                        #
    # ------------------------------------------------------------------ #

    def add_score(self, points: int) -> None:
        """Increase score; track timestamp of first ever solve."""
        self.score += points
        if self.first_solve_timestamp is None:
            self.first_solve_timestamp = datetime.now(timezone.utc)

    def add_xp(self, xp_amount: int) -> bool:
        """Add XP and recalculate level. Returns True if level changed."""
        from app.utils.gamification import xp_for_level
        self.xp += xp_amount
        old_level = self.level
        # Recalculate level
        new_level = 1
        while xp_for_level(new_level + 1) <= self.xp:
            new_level += 1
        self.level = new_level
        return new_level > old_level

    def update_streak(self) -> None:
        """Update daily login streak."""
        now = datetime.now(timezone.utc)
        if self.last_active is None:
            self.streak_days = 1
        else:
            delta = (now.date() - self.last_active.date()).days
            if delta == 1:
                self.streak_days += 1
            elif delta > 1:
                self.streak_days = 1
            # delta == 0 → same day, no change
        self.last_active = now

    def generate_api_token(self) -> str:
        """Generate a unique API token."""
        import secrets
        self.api_token = secrets.token_hex(32)
        return self.api_token

    # ------------------------------------------------------------------ #
    # Properties                                                           #
    # ------------------------------------------------------------------ #

    @property
    def rank_title(self) -> str:
        from app.utils.gamification import get_rank_title
        return get_rank_title(self.level)

    @property
    def rank_icon(self) -> str:
        from app.utils.gamification import get_rank_icon
        return get_rank_icon(self.level)

    @property
    def xp_progress(self) -> dict:
        """Return current XP progress within level."""
        from app.utils.gamification import xp_for_level
        current_threshold = xp_for_level(self.level)
        next_threshold = xp_for_level(self.level + 1)
        xp_in_level = self.xp - current_threshold
        xp_needed = next_threshold - current_threshold
        pct = min(100, int((xp_in_level / xp_needed) * 100)) if xp_needed > 0 else 100
        return {"current": xp_in_level, "needed": xp_needed, "percent": pct}

    @property
    def current_team(self):
        """Return the user's current team, if any."""
        from app.models.team import TeamMember
        membership = TeamMember.query.filter_by(user_id=self.id).first()
        return membership.team if membership else None

    @property
    def solved_challenges(self):
        """Return list of challenges this user solved correctly."""
        from app.models.submission import Submission

        return (
            self.submissions.filter_by(is_correct=True)
            .with_entities(Submission.challenge_id)
            .all()
        )

    @property
    def solve_count(self) -> int:
        return self.submissions.filter_by(is_correct=True).count()

    @property
    def is_active(self) -> bool:  # Flask-Login interface
        return not self.banned

    @staticmethod
    def validate_username(username: str) -> bool:
        """Only alphanumeric + underscores, 3–32 chars."""
        return bool(re.match(r"^[a-zA-Z0-9_]{3,32}$", username))

    def __repr__(self) -> str:
        return f"<User {self.username!r} score={self.score}>"
