from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models import Feedback
from forms import FeedbackForm


bp = Blueprint("feedback", __name__, url_prefix="/feedback")


@bp.route("/", methods=["GET", "POST"])
def submit():
    form = FeedbackForm()
    if form.validate_on_submit():
        fb = Feedback(
            name=form.name.data,
            email=form.email.data,
            category=form.category.data,
            content=form.content.data,
        )
        db.session.add(fb)
        db.session.commit()
        flash("已收到您的留言，感谢反馈！", "success")
        return redirect(url_for("feedback.submit"))

    # Show recent messages for quick context (non-sensitive, no auth)
    recent = Feedback.query.order_by(Feedback.created_at.desc()).limit(10).all()
    return render_template("feedback/index.html", form=form, recent=recent)


@bp.route("/admin", methods=["GET"])
@login_required
def admin_list():
    if not current_user.is_admin:
        flash("无权限", "danger")
        return redirect(url_for("feedback.submit"))
    items = Feedback.query.order_by(Feedback.created_at.desc()).all()
    return render_template("feedback/admin.html", items=items)


@bp.route("/admin/<int:feedback_id>/review", methods=["POST"])
@login_required
def mark_reviewed(feedback_id):
    if not current_user.is_admin:
        flash("无权限", "danger")
        return redirect(url_for("feedback.submit"))
    item = Feedback.query.get_or_404(feedback_id)
    item.is_reviewed = True
    db.session.commit()
    flash("已标记为已处理", "success")
    return redirect(url_for("feedback.admin_list"))
