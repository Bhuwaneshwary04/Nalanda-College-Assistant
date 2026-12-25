
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)

from app.extensions import db
from app.models.admin import Admin
from app.models.faq import FAQ
from app.models.chat_message import ChatMessage
from app.models.unanswered_question import UnansweredQuestion


# ==========================================
# ADMIN ACCOUNT SERVICES
# ==========================================

# Create a new admin account
def create_admin(username, password):

    username = username.strip()

    existing_admin = Admin.query.filter_by(
        username=username
    ).first()

    if existing_admin:
        raise ValueError("Admin username already exists.")

    admin = Admin(
        username=username,
        password_hash=generate_password_hash(password)
    )

    db.session.add(admin)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return admin


# Authenticate admin
def authenticate_admin(username, password):

    admin = Admin.query.filter_by(
        username=username.strip()
    ).first()

    if admin and check_password_hash(
        admin.password_hash,
        password
    ):
        return admin

    return None


# ==========================================
# FAQ MANAGEMENT SERVICES
# ==========================================

# Clean and organize alternative questions
def clean_question_variants(question_variants, main_question):

    variants = []
    seen = {main_question.strip().casefold()}

    for line in (question_variants or "").splitlines():

        variant = line.strip()

        if variant and variant.casefold() not in seen:
            seen.add(variant.casefold())
            variants.append(variant)

    return "\n".join(variants) or None


# Create a new FAQ
def create_faq(
    question,
    answer,
    category,
    admin_id,
    question_variants=None
):

    faq = FAQ(
        question=question.strip(),
        question_variants=clean_question_variants(
            question_variants,
            question
        ),
        answer=answer.strip(),
        category=category,
        admin_id=admin_id
    )

    db.session.add(faq)

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return faq


# Retrieve all FAQs
def get_all_faqs():

    return FAQ.query.order_by(
        FAQ.created_at.desc()
    ).all()


# Retrieve FAQ by ID
def get_faq_by_id(faq_id):

    return db.session.get(FAQ, faq_id)


# Update an existing FAQ
def update_faq(
    faq,
    question,
    answer,
    category,
    question_variants=None
):

    faq.question = question.strip()

    faq.question_variants = clean_question_variants(
        question_variants,
        question
    )

    faq.answer = answer.strip()
    faq.category = category

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return faq


# Delete FAQ safely
def delete_faq(faq):

    try:
        # Preserve existing chat history
        ChatMessage.query.filter_by(
            matched_faq_id=faq.faq_id
        ).update(
            {ChatMessage.matched_faq_id: None},
            synchronize_session=False
        )

        db.session.delete(faq)
        db.session.commit()

    except Exception:
        db.session.rollback()
        raise


# ==========================================
# UNANSWERED QUESTIONS MANAGEMENT
# ==========================================

# Retrieve all pending unanswered questions
def get_all_unanswered_questions():

    return (
        UnansweredQuestion.query
        .join(UnansweredQuestion.message)
        .filter(
            UnansweredQuestion.status == "Pending"
        )
        .order_by(
            UnansweredQuestion.created_at.desc()
        )
        .all()
    )
