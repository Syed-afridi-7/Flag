"""
app/blueprints/profile/routes.py — User profile with gamification.
Shows XP, level, rank, achievements, heatmap, category radar, and submission history.
"""
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from flask import render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user

from app.blueprints.profile import profile_bp
from app.extensions import db
from app.models.user import User
from app.models.submission import Submission
from app.models.challenge import Challenge, CATEGORIES
from app.models.achievement import Achievement, UserAchievement


@profile_bp.route("/")
@login_required
def my_profile():
    return redirect(url_for("profile.view_profile", username=current_user.username))


@profile_bp.route("/<username>")
@login_required
def view_profile(username: str):
    user = User.query.filter_by(username=username).first_or_404()

    # Solved challenges (correct submissions)
    solved_subs = (
        Submission.query
        .filter_by(user_id=user.id, is_correct=True)
        .order_by(Submission.created_at.desc())
        .all()
    )
    challenge_ids = [s.challenge_id for s in solved_subs]
    solved_challenges = Challenge.query.filter(Challenge.id.in_(challenge_ids)).all() if challenge_ids else []
    solved_map = {c.id: c for c in solved_challenges}

    # All recent submissions (last 50)
    recent_subs = (
        Submission.query
        .filter_by(user_id=user.id)
        .order_by(Submission.created_at.desc())
        .limit(50)
        .all()
    )

    # Category breakdown
    category_stats = {}
    for sub in solved_subs:
        ch = solved_map.get(sub.challenge_id)
        if ch:
            category_stats[ch.category] = category_stats.get(ch.category, 0) + 1

    # Category totals for radar chart
    category_totals = {}
    for cat in CATEGORIES:
        total = Challenge.query.filter_by(category=cat, active=True).count()
        if total > 0:
            category_totals[cat] = total

    # Achievements
    user_achievements = (
        UserAchievement.query
        .filter_by(user_id=user.id)
        .order_by(UserAchievement.earned_at.desc())
        .all()
    )
    earned_ach_ids = {ua.achievement_id for ua in user_achievements}
    all_achievements = Achievement.query.all()

    # Activity heatmap (last 365 days)
    heatmap_data = _build_heatmap(user.id)

    # Rank position
    rank_position = (
        User.query
        .filter(User.score > user.score, User.banned == False)
        .count()
    ) + 1

    return render_template(
        "profile/profile.html",
        profile_user=user,
        solved_subs=solved_subs,
        solved_map=solved_map,
        recent_subs=recent_subs,
        category_stats=category_stats,
        category_totals=category_totals,
        user_achievements=user_achievements,
        earned_ach_ids=earned_ach_ids,
        all_achievements=all_achievements,
        heatmap_data=heatmap_data,
        rank_position=rank_position,
    )


@profile_bp.route("/<username>/edit", methods=["POST"])
@login_required
def edit_profile(username: str):
    """Update user bio."""
    if current_user.username != username:
        flash("You can only edit your own profile.", "danger")
        return redirect(url_for("profile.view_profile", username=username))

    bio = request.form.get("bio", "").strip()[:500]
    current_user.bio = bio
    db.session.commit()
    flash("Profile updated.", "success")
    return redirect(url_for("profile.view_profile", username=username))


@profile_bp.route("/onboard", methods=["POST"])
@login_required
def mark_onboarded():
    """Mark the user as onboarded (dismiss welcome modal)."""
    current_user.onboarded = True
    db.session.commit()
    return redirect(url_for("challenges.list_challenges"))


def _build_heatmap(user_id: int) -> list:
    """Build a 365-day activity heatmap for the user."""
    now = datetime.now(timezone.utc)
    start = now - timedelta(days=364)

    solves = (
        Submission.query
        .filter(
            Submission.user_id == user_id,
            Submission.is_correct == True,
            Submission.created_at >= start,
        )
        .all()
    )

    day_counts = defaultdict(int)
    for s in solves:
        day_key = s.created_at.strftime("%Y-%m-%d")
        day_counts[day_key] += 1

    heatmap = []
    for i in range(365):
        day = start + timedelta(days=i)
        key = day.strftime("%Y-%m-%d")
        count = day_counts.get(key, 0)
        level = 0
        if count == 1:
            level = 1
        elif count == 2:
            level = 2
        elif count == 3:
            level = 3
        elif count >= 4:
            level = 4
        heatmap.append({
            "date": key,
            "count": count,
            "level": level,
            "weekday": day.weekday(),
        })

    return heatmap
