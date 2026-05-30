"""
app/blueprints/teams/routes.py — Team creation, management, and leaderboard.
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from app.blueprints.teams import teams_bp
from app.extensions import db, limiter
from app.models.team import Team, TeamMember
from app.models.notification import Notification
from app.models.audit_log import AuditLog


@teams_bp.route("/")
@login_required
def teams_list():
    """List all teams with their scores."""
    teams = Team.query.order_by(Team.created_at.desc()).all()
    team_data = []
    for t in teams:
        team_data.append({
            "team": t,
            "score": t.total_score,
            "members": t.member_count,
        })
    team_data.sort(key=lambda x: x["score"], reverse=True)
    return render_template("teams/list.html", teams=team_data, user_team=current_user.current_team)


@teams_bp.route("/create", methods=["GET", "POST"])
@login_required
@limiter.limit("5 per hour")
def create_team():
    """Create a new team."""
    if current_user.current_team:
        flash("You're already in a team. Leave first.", "warning")
        return redirect(url_for("teams.teams_list"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()

        if not name or len(name) < 3 or len(name) > 50:
            flash("Team name must be 3-50 characters.", "danger")
            return redirect(url_for("teams.create_team"))

        if Team.query.filter_by(name=name).first():
            flash("Team name already taken.", "danger")
            return redirect(url_for("teams.create_team"))

        team = Team(
            name=name,
            description=description[:500],
            captain_id=current_user.id,
            invite_code=Team.generate_invite_code(),
        )
        db.session.add(team)
        db.session.flush()

        member = TeamMember(team_id=team.id, user_id=current_user.id)
        db.session.add(member)

        AuditLog.log(
            action="team_create",
            user_id=current_user.id,
            target_id=team.id,
            target_type="team",
            ip_address=request.remote_addr,
            details={"team_name": name},
        )
        db.session.commit()
        flash(f"Team '{name}' created! Share invite code: {team.invite_code}", "success")
        return redirect(url_for("teams.team_detail", team_id=team.id))

    return render_template("teams/create.html")


@teams_bp.route("/<int:team_id>")
@login_required
def team_detail(team_id):
    """View team details."""
    team = Team.query.get_or_404(team_id)
    members = TeamMember.query.filter_by(team_id=team.id).all()
    return render_template("teams/detail.html", team=team, members=members)


@teams_bp.route("/join", methods=["POST"])
@login_required
@limiter.limit("10 per hour")
def join_team():
    """Join a team via invite code."""
    if current_user.current_team:
        flash("You're already in a team. Leave first.", "warning")
        return redirect(url_for("teams.teams_list"))

    code = request.form.get("invite_code", "").strip()
    team = Team.query.filter_by(invite_code=code).first()

    if not team:
        flash("Invalid invite code.", "danger")
        return redirect(url_for("teams.teams_list"))

    member = TeamMember(team_id=team.id, user_id=current_user.id)
    db.session.add(member)

    Notification.create(
        user_id=team.captain_id,
        type="team",
        title="New Team Member",
        message=f"{current_user.username} joined your team {team.name}!",
        icon="🤝",
        link=url_for("teams.team_detail", team_id=team.id),
    )

    db.session.commit()
    flash(f"Joined team '{team.name}'!", "success")
    return redirect(url_for("teams.team_detail", team_id=team.id))


@teams_bp.route("/leave", methods=["POST"])
@login_required
def leave_team():
    """Leave current team."""
    membership = TeamMember.query.filter_by(user_id=current_user.id).first()
    if not membership:
        flash("You're not in a team.", "warning")
        return redirect(url_for("teams.teams_list"))

    team = membership.team

    # If captain is leaving, delete team or transfer
    if team.captain_id == current_user.id:
        other = TeamMember.query.filter(
            TeamMember.team_id == team.id,
            TeamMember.user_id != current_user.id
        ).first()
        if other:
            team.captain_id = other.user_id
        else:
            db.session.delete(team)

    db.session.delete(membership)
    db.session.commit()
    flash("You left the team.", "info")
    return redirect(url_for("teams.teams_list"))
