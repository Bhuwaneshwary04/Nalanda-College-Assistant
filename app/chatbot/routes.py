
from secrets import token_urlsafe

from flask import Blueprint, request, jsonify

from app.extensions import db, csrf
from app.chatbot.services import find_matching_faq_with_analysis
from app.chatbot.suggestions import get_follow_up_suggestions
from app.chatbot.context import resolve_context, extract_courses

from app.models.user import User
from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage
from app.models.feedback import Feedback
from app.models.unanswered_question import UnansweredQuestion


chatbot_bp = Blueprint("chatbot", __name__)


@chatbot_bp.route("/api/chat", methods=["POST"])
@csrf.exempt
def chat():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Invalid request."
        }), 400

    message = data.get("message", "")

    if not isinstance(message, str):
        return jsonify({
            "success": False,
            "error": "Message must be text."
        }), 400

    message = message.strip()

    if not message:
        return jsonify({
            "success": False,
            "error": "Message cannot be empty."
        }), 400

    # Get existing session token, if provided
    session_token = data.get("session_token")

    if session_token is not None and not isinstance(session_token, str):
        return jsonify({
            "success": False,
            "error": "Invalid session token."
        }), 400

    try:

        # Retrieve existing chat session
        if session_token:

            chat_session = ChatSession.query.filter_by(
                session_token=session_token,
                ended_at=None
            ).first()

            if not chat_session:
                return jsonify({
                    "success": False,
                    "error": "Chat session not found."
                }), 404

        else:

            # Create anonymous student record
            student = User()

            db.session.add(student)
            db.session.flush()

            # Create a new chat session
            session_token = token_urlsafe(32)

            chat_session = ChatSession(
                user_id=student.user_id,
                session_token=session_token
            )

            db.session.add(chat_session)
            db.session.flush()

        # Resolve conversational context
        resolved_question, context_analysis = resolve_context(
            message,
            chat_session.session_id
        )

        if context_analysis["blocked"]:

            matched_faq = None

            nlp_analysis = {
                "original_text": message,
                "matching_method": "Context Validation",
                "matched": False,
                "matched_faq_id": None,
                "reason": context_analysis["reason"]
            }

        else:

            matched_faq, nlp_analysis = (
                find_matching_faq_with_analysis(
                    resolved_question
                )
            )

            # Validate context-based matches
            if context_analysis["context_used"] and matched_faq:

                requested_course = (
                    context_analysis["current_course"].lower()
                )

                valid_course = (
                    extract_courses(matched_faq.question)
                    == {requested_course}
                )

                valid_category = (
                    matched_faq.category
                    == context_analysis["previous_category"]
                )

                # Require an exact reconstructed FAQ match
                valid_topic = (
                    nlp_analysis.get("matching_method")
                    == "Exact Match"
                )

                if not (
                    valid_course and valid_category and valid_topic
                ):

                    matched_faq = None

                    nlp_analysis["matched"] = False
                    nlp_analysis["matched_faq_id"] = None
                    nlp_analysis["reason"] = (
                        "Context match failed validation"
                    )

        suggestions = get_follow_up_suggestions(matched_faq)

        if matched_faq:
            reply = matched_faq.answer
        else:
            reply = (
                "Sorry, I couldn't find an answer to your question. "
                "Please try asking differently."
            )

        # Save student's message
        student_message = ChatMessage(
            session_id=chat_session.session_id,
            sender="user",
            message_text=message,
            is_answered=(matched_faq is not None)
        )

        db.session.add(student_message)
        db.session.flush()

        # Save unanswered question for admin review
        if not matched_faq:

            unanswered = UnansweredQuestion(
                message_id=student_message.message_id
            )

            db.session.add(unanswered)

        # Save chatbot response
        bot_message = ChatMessage(
            session_id=chat_session.session_id,
            matched_faq_id=(
                matched_faq.faq_id if matched_faq else None
            ),
            sender="bot",
            message_text=reply,
            is_answered=True
        )

        db.session.add(bot_message)

        # Save all conversation records
        db.session.commit()

        return jsonify({
            "success": True,
            "user_message": message,
            "bot_message_id": bot_message.message_id,
            "reply": reply,
            "matched": matched_faq is not None,
            "faq_id": (
                matched_faq.faq_id if matched_faq else None
            ),
            "session_token": session_token,
            "suggestions": suggestions,
            "context_analysis": context_analysis,
            "nlp_analysis": nlp_analysis
        }), 200

    except Exception:

        db.session.rollback()

        return jsonify({
            "success": False,
            "error": "Unable to save the conversation."
        }), 500


# ==========================================
# STUDENT FEEDBACK
# ==========================================

@chatbot_bp.route("/api/feedback", methods=["POST"])
@csrf.exempt
def submit_feedback():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Invalid request."
        }), 400

    message_id = data.get("message_id")
    session_token = data.get("session_token")
    rating = data.get("rating")
    comment = data.get("comment", "")

    if type(message_id) is not int or message_id < 1:
        return jsonify({
            "success": False,
            "error": "Invalid message ID."
        }), 400

    if type(rating) is not int or not 1 <= rating <= 5:
        return jsonify({
            "success": False,
            "error": "Rating must be between 1 and 5."
        }), 400

    if not isinstance(session_token, str) or not session_token:
        return jsonify({
            "success": False,
            "error": "Invalid session."
        }), 400

    if not isinstance(comment, str) or len(comment) > 1000:
        return jsonify({
            "success": False,
            "error": "Invalid feedback comment."
        }), 400

    try:

        chat_session = ChatSession.query.filter_by(
            session_token=session_token,
            ended_at=None
        ).first()

        if not chat_session:
            return jsonify({
                "success": False,
                "error": "Session not found."
            }), 404

        bot_message = ChatMessage.query.filter_by(
            message_id=message_id,
            session_id=chat_session.session_id,
            sender="bot"
        ).first()

        if not bot_message:
            return jsonify({
                "success": False,
                "error": "Chatbot response not found."
            }), 404

        existing = Feedback.query.filter_by(
            message_id=message_id
        ).first()

        if existing:
            return jsonify({
                "success": False,
                "error": "Feedback already submitted."
            }), 409

        feedback = Feedback(
            message_id=message_id,
            rating=rating,
            comment=comment.strip() or None
        )

        db.session.add(feedback)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Thank you for your feedback!"
        }), 201

    except Exception:

        db.session.rollback()

        return jsonify({
            "success": False,
            "error": "Unable to save feedback."
        }), 500


# ==========================================
# STUDENT ENQUIRY
# ==========================================

from flask import render_template, redirect, url_for, flash
from app.models.enquiry import Enquiry
import re


@chatbot_bp.route("/enquiry", methods=["GET", "POST"])
def submit_enquiry():

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        email_parts = email.split("@")

        email_valid = (
            len(email_parts) == 2
            and bool(email_parts[0])
            and "." in email_parts[1]
            and not any(c.isspace() for c in email)
            and len(email) <= 255
        )

        phone_digits = "".join(
            c for c in phone if c.isdigit()
        )

        phone_valid = (
            7 <= len(phone_digits) <= 15
            and len(phone) <= 20
            and all(
                c.isdigit() or c in "+ ()-"
                for c in phone
            )
        )

        valid = (
            2 <= len(full_name) <= 120
            and email_valid
            and phone_valid
            and 1 <= len(subject) <= 200
            and 1 <= len(message) <= 2000
        )

        if not valid:

            flash("Please enter valid enquiry details.", "danger")

            return render_template(
                "user/enquiry.html"
            ), 400

        try:

            student = User(
                full_name=full_name,
                email=email,
                phone=phone
            )

            db.session.add(student)
            db.session.flush()

            enquiry = Enquiry(
                user_id=student.user_id,
                subject=subject,
                message=message,
                status="Pending"
            )

            db.session.add(enquiry)
            db.session.commit()

            flash(
                "Your enquiry has been submitted successfully!",
                "success"
            )

            return redirect(
                url_for("chatbot.submit_enquiry")
            )

        except Exception:

            db.session.rollback()

            flash(
                "Unable to submit enquiry. Please try again.",
                "danger"
            )

    return render_template("user/enquiry.html")
