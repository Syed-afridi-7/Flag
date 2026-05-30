"""
app/blueprints/notifications/routes.py — Notification API endpoints for AJAX.
"""
from datetime import datetime, timezone
from flask import jsonify
from flask_login import login_required, current_user

from app.blueprints.notifications import notifications_bp
from app.extensions import db
from app.models.notification import Notification


def _time_ago(dt):
    """Human-readable time ago string."""
    now = datetime.now(timezone.utc)
    diff = now - dt
    seconds = diff.total_seconds()
    if seconds < 60:
        return "just now"
    elif seconds < 3600:
        mins = int(seconds / 60)
        return f"{mins}m ago"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours}h ago"
    else:
        days = int(seconds / 86400)
        return f"{days}d ago"


@notifications_bp.route("/api/recent")
@login_required
def api_recent():
    """Return the 20 most recent notifications for the current user."""
    notifs = (
        Notification.query
        .filter_by(user_id=current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(20)
        .all()
    )
    unread = Notification.query.filter_by(user_id=current_user.id, read=False).count()
    return jsonify({
        "notifications": [
            {
                "id": n.id,
                "type": n.type,
                "title": n.title,
                "message": n.message,
                "icon": n.icon,
                "link": n.link or "#",
                "read": n.read,
                "time_ago": _time_ago(n.created_at),
            }
            for n in notifs
        ],
        "unread_count": unread,
    })


@notifications_bp.route("/api/count")
@login_required
def api_count():
    """Return unread notification count."""
    unread = Notification.query.filter_by(user_id=current_user.id, read=False).count()
    return jsonify({"unread_count": unread})


@notifications_bp.route("/api/<int:notif_id>/read", methods=["POST"])
@login_required
def mark_read(notif_id):
    """Mark a single notification as read."""
    notif = Notification.query.filter_by(id=notif_id, user_id=current_user.id).first_or_404()
    notif.read = True
    db.session.commit()
    return jsonify({"ok": True})


@notifications_bp.route("/api/read-all", methods=["POST"])
@login_required
def mark_all_read():
    """Mark all notifications as read."""
    Notification.query.filter_by(user_id=current_user.id, read=False).update({"read": True})
    db.session.commit()
    return jsonify({"ok": True})
