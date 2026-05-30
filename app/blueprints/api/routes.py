"""
app/blueprints/api/routes.py — RESTful JSON API for programmatic access.
"""
from functools import wraps
from flask import jsonify, request
from flask_login import current_user

from app.blueprints.api import api_bp
from app.extensions import db, limiter, csrf
from app.models.user import User
from app.models.challenge import Challenge
from app.models.submission import Submission
from app.utils.flag_crypto import verify_flag, hash_flag


def api_token_required(f):
    """Decorator requiring a valid API token."""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("X-API-Token") or request.args.get("token")
        if not token:
            return jsonify({"error": "Missing API token"}), 401
        user = User.query.filter_by(api_token=token).first()
        if not user:
            return jsonify({"error": "Invalid API token"}), 401
        if user.banned:
            return jsonify({"error": "Account banned"}), 403
        request.api_user = user
        return f(*args, **kwargs)
    return decorated


@api_bp.route("/challenges")
@limiter.limit("60 per minute")
def list_challenges():
    """List all active challenges."""
    challenges = Challenge.query.filter_by(active=True).order_by(
        Challenge.category, Challenge.points
    ).all()
    return jsonify({
        "challenges": [
            {
                "id": c.id,
                "title": c.title,
                "slug": c.slug,
                "category": c.category,
                "difficulty": c.difficulty,
                "points": c.points,
                "solve_count": c.solve_count,
                "has_file": c.has_file(),
            }
            for c in challenges
        ]
    })


@api_bp.route("/leaderboard")
@limiter.limit("60 per minute")
def leaderboard():
    """Public leaderboard."""
    from app.services.scoreboard_service import get_leaderboard
    board = get_leaderboard(limit=50)
    return jsonify({"leaderboard": board})


@api_bp.route("/user/<username>/stats")
@limiter.limit("60 per minute")
def user_stats(username):
    """Public user stats."""
    user = User.query.filter_by(username=username).first_or_404()
    return jsonify({
        "username": user.username,
        "score": user.score,
        "xp": user.xp,
        "level": user.level,
        "rank": user.rank_title,
        "solve_count": user.solve_count,
        "member_since": user.created_at.isoformat() if user.created_at else None,
    })


@api_bp.route("/flag", methods=["POST"])
@csrf.exempt
@api_token_required
@limiter.limit("5 per minute; 30 per hour")
def submit_flag():
    """Submit a flag via API."""
    data = request.get_json(silent=True) or {}
    challenge_slug = data.get("challenge")
    flag_value = data.get("flag", "").strip()

    if not challenge_slug or not flag_value:
        return jsonify({"error": "Missing 'challenge' or 'flag' field"}), 400

    challenge = Challenge.query.filter_by(slug=challenge_slug, active=True).first()
    if not challenge:
        return jsonify({"error": "Challenge not found"}), 404

    user = request.api_user

    # Check already solved
    existing = Submission.query.filter_by(
        user_id=user.id, challenge_id=challenge.id, is_correct=True
    ).first()
    if existing:
        return jsonify({"correct": True, "message": "Already solved", "points": 0})

    is_correct = verify_flag(flag_value, challenge.flag_hash)

    sub = Submission(
        user_id=user.id,
        challenge_id=challenge.id,
        submitted_flag_hash=hash_flag(flag_value),
        is_correct=is_correct,
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string[:512],
        points_earned=challenge.points if is_correct else 0,
    )
    db.session.add(sub)

    if is_correct:
        user.add_score(challenge.points)
        challenge.solve_count += 1

    db.session.commit()

    return jsonify({
        "correct": is_correct,
        "message": "Correct!" if is_correct else "Wrong flag",
        "points": challenge.points if is_correct else 0,
    })
