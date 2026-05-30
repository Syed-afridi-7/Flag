"""
app/blueprints/challenges/routes.py — Challenge list, detail, flag submit, hint unlock.
Rate-limited flag submissions with SHA-256 verification and duplicate-solve prevention.
Integrated with XP/achievement/notification systems.
"""
from datetime import datetime, timezone
from flask import (
    render_template, redirect, url_for, flash, request, abort, session
)
from flask_login import login_required, current_user
from sqlalchemy import func

from app.blueprints.challenges import challenges_bp
from app.extensions import db, limiter
from app.models.challenge import Challenge, Hint, HintUnlock
from app.models.submission import Submission
from app.models.user import User
from app.models.audit_log import AuditLog
from app.models.notification import Notification
from app.forms.challenge_forms import FlagSubmitForm, HintUnlockForm
from app.utils.flag_crypto import verify_flag, hash_flag
from app.utils.gamification import calculate_xp


@challenges_bp.route("/")
@login_required
def list_challenges():
    """Show all active challenges grouped by category."""
    challenges = Challenge.query.filter_by(active=True).order_by(
        Challenge.category, Challenge.points
    ).all()

    # Build set of solved challenge IDs for the current user
    solved_ids = set()
    if current_user.is_authenticated:
        solved = (
            Submission.query
            .filter_by(user_id=current_user.id, is_correct=True)
            .with_entities(Submission.challenge_id)
            .all()
        )
        solved_ids = {row[0] for row in solved}

    # Group by category
    categories = {}
    for ch in challenges:
        categories.setdefault(ch.category, []).append(ch)

    return render_template(
        "challenges/list.html",
        categories=categories,
        solved_ids=solved_ids,
    )


@challenges_bp.route("/<slug>")
@login_required
def challenge_detail(slug: str):
    """Show a single challenge detail page."""
    challenge = Challenge.query.filter_by(slug=slug, active=True).first_or_404()

    # Check if user already solved this
    already_solved = Submission.query.filter_by(
        user_id=current_user.id,
        challenge_id=challenge.id,
        is_correct=True,
    ).first()

    # Unlocked hints for this user
    unlocked_hint_ids = set(
        row[0] for row in
        HintUnlock.query
        .filter_by(user_id=current_user.id)
        .join(Hint)
        .filter(Hint.challenge_id == challenge.id)
        .with_entities(HintUnlock.hint_id)
        .all()
    )

    # Related challenges (same category, different challenge)
    related = (
        Challenge.query
        .filter_by(category=challenge.category, active=True)
        .filter(Challenge.id != challenge.id)
        .order_by(Challenge.points)
        .limit(3)
        .all()
    )

    # Recent solvers
    recent_solvers = (
        Submission.query
        .filter_by(challenge_id=challenge.id, is_correct=True)
        .order_by(Submission.created_at.asc())
        .limit(5)
        .all()
    )

    # Check if we should show celebration (from session flag)
    show_celebration = session.pop("celebrate", None)

    form = FlagSubmitForm()
    hint_form = HintUnlockForm()

    return render_template(
        "challenges/detail.html",
        challenge=challenge,
        already_solved=already_solved,
        unlocked_hint_ids=unlocked_hint_ids,
        form=form,
        hint_form=hint_form,
        related=related,
        recent_solvers=recent_solvers,
        show_celebration=show_celebration,
    )


@challenges_bp.route("/<slug>/submit", methods=["POST"])
@login_required
@limiter.limit("5 per minute; 30 per hour")
def submit_flag(slug: str):
    """Validate a flag submission with XP, achievements, and notifications."""
    challenge = Challenge.query.filter_by(slug=slug, active=True).first_or_404()

    # Prevent duplicate correct solve
    existing_solve = Submission.query.filter_by(
        user_id=current_user.id,
        challenge_id=challenge.id,
        is_correct=True,
    ).first()
    if existing_solve:
        flash("You have already solved this challenge!", "info")
        return redirect(url_for("challenges.challenge_detail", slug=slug))

    form = FlagSubmitForm()
    if not form.validate_on_submit():
        flash("Invalid form submission.", "danger")
        return redirect(url_for("challenges.challenge_detail", slug=slug))

    submitted = form.flag.data.strip()
    is_correct = verify_flag(submitted, challenge.flag_hash)
    submitted_hash = hash_flag(submitted)

    # Count hints used for this challenge
    hints_used = (
        HintUnlock.query
        .filter_by(user_id=current_user.id)
        .join(Hint)
        .filter(Hint.challenge_id == challenge.id)
        .count()
    )

    # Log the submission
    sub = Submission(
        user_id=current_user.id,
        challenge_id=challenge.id,
        submitted_flag_hash=submitted_hash,
        is_correct=is_correct,
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string[:512],
        points_earned=challenge.points if is_correct else 0,
        hint_used=hints_used > 0,
    )
    db.session.add(sub)

    if is_correct:
        # Check for first blood
        is_first_blood = challenge.solve_count == 0

        # Add score
        current_user.add_score(challenge.points)
        challenge.solve_count += 1

        # Calculate and add XP
        current_user.update_streak()
        xp_earned = calculate_xp(
            base_points=challenge.points,
            difficulty=challenge.difficulty,
            is_first_blood=is_first_blood,
            hints_used=hints_used,
            streak_days=current_user.streak_days,
        )
        leveled_up = current_user.add_xp(xp_earned)

        # Audit log
        AuditLog.log(
            action="flag_submit_correct",
            user_id=current_user.id,
            target_id=challenge.id,
            target_type="challenge",
            ip_address=request.remote_addr,
            details={
                "challenge": challenge.title,
                "points": challenge.points,
                "xp": xp_earned,
                "first_blood": is_first_blood,
            },
        )

        # Create notifications
        Notification.create(
            user_id=current_user.id,
            type="solve",
            title=f"Challenge Solved!",
            message=f"You solved '{challenge.title}' for {challenge.points}pts (+{xp_earned} XP)",
            icon="🏆",
            link=url_for("challenges.challenge_detail", slug=slug),
        )

        if is_first_blood:
            Notification.create(
                user_id=current_user.id,
                type="first_blood",
                title="First Blood!",
                message=f"You got first blood on '{challenge.title}'!",
                icon="🩸",
                link=url_for("challenges.challenge_detail", slug=slug),
            )

        if leveled_up:
            Notification.create(
                user_id=current_user.id,
                type="rank_up",
                title="Level Up!",
                message=f"You reached Level {current_user.level} — {current_user.rank_title}!",
                icon="⬆️",
                link=url_for("profile.view_profile", username=current_user.username),
            )

        # Check achievements
        _check_achievements(current_user, challenge, is_first_blood, hints_used)

        db.session.commit()

        # Set celebration flag in session
        session["celebrate"] = challenge.points

        flash(
            f"Correct! +{challenge.points}pts +{xp_earned}XP{' — FIRST BLOOD!' if is_first_blood else ''}",
            "success",
        )
    else:
        AuditLog.log(
            action="flag_submit_wrong",
            user_id=current_user.id,
            target_id=challenge.id,
            target_type="challenge",
            ip_address=request.remote_addr,
        )
        db.session.commit()
        # Set wrong-flag session flag for shake animation
        session["wrong_flag"] = True
        flash("Wrong flag. Keep trying!", "danger")

    return redirect(url_for("challenges.challenge_detail", slug=slug))


def _check_achievements(user, challenge, is_first_blood, hints_used):
    """Check and award achievements after a solve."""
    from app.models.achievement import Achievement, UserAchievement

    def _award(code):
        ach = Achievement.query.filter_by(code=code).first()
        if not ach:
            return
        existing = UserAchievement.query.filter_by(
            user_id=user.id, achievement_id=ach.id
        ).first()
        if existing:
            return
        ua = UserAchievement(user_id=user.id, achievement_id=ach.id)
        db.session.add(ua)
        user.add_xp(ach.xp_reward)
        Notification.create(
            user_id=user.id,
            type="achievement",
            title="Achievement Unlocked!",
            message=f"{ach.icon} {ach.name} — {ach.description}",
            icon=ach.icon,
            link=url_for("profile.view_profile", username=user.username),
        )

    solve_count = user.solve_count

    # First solve
    if solve_count == 1:
        _award("first_solve")

    # 10 solves
    if solve_count >= 10:
        _award("ten_solves")

    # First blood
    if is_first_blood:
        _award("first_blood")

    # No hints used
    if hints_used == 0:
        _award("perfectionist")

    # Streak achievements
    if user.streak_days >= 3:
        _award("streak_3")
    if user.streak_days >= 7:
        _award("streak_7")

    # Night owl (midnight to 5am UTC)
    now = datetime.now(timezone.utc)
    if 0 <= now.hour < 5:
        _award("night_owl")

    # Category mastery checks
    _check_category_mastery(user, challenge.category)

    # All categories check
    _check_all_categories(user)

    # Top 10 check
    from app.services.scoreboard_service import get_leaderboard
    board = get_leaderboard(limit=10)
    if any(e.get("username") == user.username for e in board):
        _award("top_10")


def _check_category_mastery(user, category):
    """Check if user has solved all challenges in a category."""
    from app.models.achievement import Achievement, UserAchievement

    category_ach_map = {
        "crypto": "crypto_master",
        "web": "web_warrior",
        "forensics": "forensics_expert",
        "pwn": "pwn_lord",
    }
    ach_code = category_ach_map.get(category)
    if not ach_code:
        return

    total_in_cat = Challenge.query.filter_by(category=category, active=True).count()
    solved_in_cat = (
        Submission.query
        .filter_by(user_id=user.id, is_correct=True)
        .join(Challenge)
        .filter(Challenge.category == category, Challenge.active == True)
        .count()
    )

    if total_in_cat > 0 and solved_in_cat >= total_in_cat:
        ach = Achievement.query.filter_by(code=ach_code).first()
        if ach:
            existing = UserAchievement.query.filter_by(
                user_id=user.id, achievement_id=ach.id
            ).first()
            if not existing:
                ua = UserAchievement(user_id=user.id, achievement_id=ach.id)
                db.session.add(ua)
                user.add_xp(ach.xp_reward)
                Notification.create(
                    user_id=user.id,
                    type="achievement",
                    title="Achievement Unlocked!",
                    message=f"{ach.icon} {ach.name} — {ach.description}",
                    icon=ach.icon,
                )


def _check_all_categories(user):
    """Check if user has solved at least one in every category."""
    from app.models.achievement import Achievement, UserAchievement
    from app.models.challenge import CATEGORIES

    active_categories = set(
        row[0] for row in
        Challenge.query.filter_by(active=True)
        .with_entities(Challenge.category)
        .distinct()
        .all()
    )

    solved_categories = set(
        row[0] for row in
        Submission.query
        .filter_by(user_id=user.id, is_correct=True)
        .join(Challenge)
        .filter(Challenge.active == True)
        .with_entities(Challenge.category)
        .distinct()
        .all()
    )

    if active_categories and solved_categories >= active_categories:
        ach = Achievement.query.filter_by(code="all_categories").first()
        if ach:
            existing = UserAchievement.query.filter_by(
                user_id=user.id, achievement_id=ach.id
            ).first()
            if not existing:
                ua = UserAchievement(user_id=user.id, achievement_id=ach.id)
                db.session.add(ua)
                user.add_xp(ach.xp_reward)
                Notification.create(
                    user_id=user.id,
                    type="achievement",
                    title="Achievement Unlocked!",
                    message=f"{ach.icon} {ach.name} — {ach.description}",
                    icon=ach.icon,
                )


@challenges_bp.route("/<slug>/hint/<int:hint_id>", methods=["POST"])
@login_required
@limiter.limit("10 per hour")
def unlock_hint(slug: str, hint_id: int):
    """Unlock a hint, applying score penalty once per user per hint."""
    challenge = Challenge.query.filter_by(slug=slug, active=True).first_or_404()
    hint = Hint.query.filter_by(id=hint_id, challenge_id=challenge.id).first_or_404()

    # Already unlocked?
    existing = HintUnlock.query.filter_by(
        user_id=current_user.id, hint_id=hint.id
    ).first()
    if existing:
        flash("Hint already unlocked.", "info")
        return redirect(url_for("challenges.challenge_detail", slug=slug))

    # Deduct points (floor at 0)
    penalty = min(hint.penalty_points, current_user.score)
    current_user.score = max(0, current_user.score - penalty)

    unlock = HintUnlock(user_id=current_user.id, hint_id=hint.id)
    db.session.add(unlock)
    AuditLog.log(
        action="hint_unlock",
        user_id=current_user.id,
        target_id=hint.id,
        target_type="hint",
        ip_address=request.remote_addr,
        details={"penalty": penalty},
    )
    db.session.commit()
    flash(f"Hint unlocked! -{penalty} points.", "warning")
    return redirect(url_for("challenges.challenge_detail", slug=slug))
