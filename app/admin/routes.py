
from flask import (
    Blueprint,
    jsonify,
    render_template,
    redirect,
    url_for,
    flash,
    session,
    abort
)

from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from app.extensions import db
from flask import request
from app.models.feedback import Feedback
from app.models.enquiry import Enquiry
from app.models.faq import FAQ
from app.models.chat_session import ChatSession


from app.models.admin import Admin
from app.models.unanswered_question import UnansweredQuestion

from .forms import (
    AdminLoginForm,
    StaySignedInForm,
    FAQForm
)

from .services import (
    authenticate_admin,
    create_faq,
    get_all_faqs,
    get_faq_by_id,
    update_faq,
    delete_faq,
    get_all_unanswered_questions
)


# ==========================================
# ADMIN BLUEPRINT
# ==========================================

admin_bp = Blueprint("admin", __name__)


# ==========================================
# ADMIN HEALTH CHECK
# ==========================================

@admin_bp.route("/health", methods=["GET"])
def admin_health():

    return jsonify({
        "status": "success",
        "message": "EduBot Admin Module is running!"
    })


# ==========================================
# ADMIN LOGIN
# ==========================================

@admin_bp.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))

    form = AdminLoginForm()

    if form.validate_on_submit():

        admin = authenticate_admin(
            form.username.data,
            form.password.data
        )

        if admin:

            session["pending_admin_id"] = admin.admin_id

            return redirect(url_for("admin.stay_signed_in"))

        flash(
            "Invalid username or password.",
            "danger"
        )

    return render_template(
        "admin/login.html",
        form=form
    )


# ==========================================
# STAY SIGNED IN
# ==========================================

@admin_bp.route("/stay-signed-in", methods=["GET", "POST"])
def stay_signed_in():

    if current_user.is_authenticated:
        return redirect(url_for("admin.dashboard"))

    admin_id = session.get("pending_admin_id")

    if admin_id is None:
        flash("Please log in first.", "warning")
        return redirect(url_for("admin.login"))

    try:
        admin = db.session.get(Admin, int(admin_id))

    except (TypeError, ValueError):
        admin = None

    if admin is None:

        session.pop("pending_admin_id", None)

        flash(
            "Admin account not found. Please log in again.",
            "danger"
        )

        return redirect(url_for("admin.login"))

    form = StaySignedInForm()

    if form.validate_on_submit():

        if form.stay_signed_in.data:

            session.pop("pending_admin_id", None)

            login_user(admin, remember=True)

            flash(
                "You will stay signed in on this device.",
                "success"
            )

            return redirect(url_for("admin.dashboard"))

        if form.not_now.data:

            session.pop("pending_admin_id", None)

            login_user(admin, remember=False)

            flash(
                "You are now signed in.",
                "success"
            )

            return redirect(url_for("admin.dashboard"))

    return render_template(
        "admin/stay_signed_in.html",
        form=form
    )


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@admin_bp.route("/dashboard")
@login_required
def dashboard():

    return render_template(
        "admin/dashboard.html",
        faq_count=FAQ.query.count(),
        session_count=ChatSession.query.count(),
        feedback_count=Feedback.query.count(),
        enquiry_count=Enquiry.query.count()
    )


# ==========================================
# ADMIN LOGOUT
# ==========================================

@admin_bp.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("admin.login"))


# ==========================================
# FAQ MANAGEMENT
# ==========================================

@admin_bp.route("/faqs")
@login_required
def manage_faqs():

    faqs = get_all_faqs()

    return render_template(
        "admin/faqs.html",
        faqs=faqs
    )


# ==========================================
# ADD NEW FAQ
# ==========================================

@admin_bp.route("/faqs/add", methods=["GET", "POST"])
@login_required
def add_faq():

    form = FAQForm()

    if form.validate_on_submit():

        create_faq(
            question=form.question.data,
            question_variants=form.question_variants.data,
            answer=form.answer.data,
            category=form.category.data,
            admin_id=current_user.admin_id
        )

        flash(
            "FAQ added successfully!",
            "success"
        )

        return redirect(url_for("admin.manage_faqs"))

    return render_template(
        "admin/faq_form.html",
        form=form,
        page_title="Add New FAQ"
    )


# ==========================================
# EDIT EXISTING FAQ
# ==========================================

@admin_bp.route(
    "/faqs/<int:faq_id>/edit",
    methods=["GET", "POST"]
)
@login_required
def edit_faq(faq_id):

    faq = get_faq_by_id(faq_id)

    if faq is None:
        abort(404)

    form = FAQForm(obj=faq)

    if form.validate_on_submit():

        update_faq(
            faq=faq,
            question=form.question.data,
            question_variants=form.question_variants.data,
            answer=form.answer.data,
            category=form.category.data
        )

        flash(
            "FAQ updated successfully!",
            "success"
        )

        return redirect(url_for("admin.manage_faqs"))

    return render_template(
        "admin/faq_form.html",
        form=form,
        page_title="Edit FAQ"
    )


# ==========================================
# DELETE FAQ
# ==========================================

@admin_bp.route(
    "/faqs/<int:faq_id>/delete",
    methods=["POST"]
)
@login_required
def remove_faq(faq_id):

    faq = get_faq_by_id(faq_id)

    if faq is None:
        abort(404)

    delete_faq(faq)

    flash(
        "FAQ deleted successfully!",
        "success"
    )

    return redirect(url_for("admin.manage_faqs"))


# ==========================================
# UNANSWERED QUESTIONS MANAGEMENT
# ==========================================

@admin_bp.route("/unanswered-questions")
@login_required
def manage_unanswered_questions():

    questions = get_all_unanswered_questions()

    return render_template(
        "admin/unanswered_questions.html",
        questions=questions
    )


# ==========================================
# REVIEW UNANSWERED QUESTION
# ==========================================

@admin_bp.route(
    "/unanswered-questions/<int:unanswered_id>/review",
    methods=["GET", "POST"]
)
@login_required
def review_unanswered_question(unanswered_id):

    unanswered = db.session.get(
        UnansweredQuestion,
        unanswered_id
    )

    if unanswered is None:
        abort(404)

    # Prevent reviewing an already resolved question
    if unanswered.status != "Pending":

        flash(
            "This question has already been reviewed.",
            "warning"
        )

        return redirect(
            url_for("admin.manage_unanswered_questions")
        )

    form = FAQForm()

    # Automatically fill the student's original question
    if not form.is_submitted():
        form.question.data = unanswered.message.message_text

    if form.validate_on_submit():

        # Create a new FAQ using the admin's answer
        create_faq(
            question=form.question.data,
            question_variants=form.question_variants.data,
            answer=form.answer.data,
            category=form.category.data,
            admin_id=current_user.admin_id
        )

        # Mark the unanswered question as resolved
        unanswered.status = "Resolved"
        unanswered.reviewed_by_admin_id = current_user.admin_id

        db.session.commit()

        flash(
            "Question reviewed successfully and added to FAQs!",
            "success"
        )

        return redirect(
            url_for("admin.manage_unanswered_questions")
        )

    return render_template(
        "admin/review_question.html",
        form=form,
        unanswered=unanswered
    )


# ==========================================
# FEEDBACK MANAGEMENT
# ==========================================

@admin_bp.route("/feedback")
@login_required
def manage_feedback():

    records = Feedback.query.order_by(
        Feedback.feedback_id.desc()
    ).all()

    return render_template(
        "admin/feedback.html",
        records=records
    )


# ==========================================
# STUDENT ENQUIRY MANAGEMENT
# ==========================================

@admin_bp.route("/enquiries")
@login_required
def manage_enquiries():

    enquiries = Enquiry.query.order_by(
        Enquiry.enquiry_id.desc()
    ).all()

    return render_template(
        "admin/enquiries.html",
        enquiries=enquiries
    )


@admin_bp.route(
    "/enquiries/<int:enquiry_id>/status",
    methods=["POST"]
)
@login_required
def update_enquiry_status(enquiry_id):

    enquiry = db.get_or_404(Enquiry, enquiry_id)

    status = request.form.get("status", "")

    allowed_statuses = {
        "Pending",
        "In Progress",
        "Resolved"
    }

    if status not in allowed_statuses:

        flash("Invalid enquiry status.", "danger")

        return redirect(
            url_for("admin.manage_enquiries")
        )

    try:

        enquiry.status = status
        enquiry.handled_by_admin_id = current_user.admin_id

        db.session.commit()

        flash(
            "Enquiry status updated successfully!",
            "success"
        )

    except Exception:

        db.session.rollback()

        flash(
            "Unable to update enquiry status.",
            "danger"
        )

    return redirect(
        url_for("admin.manage_enquiries")
    )
