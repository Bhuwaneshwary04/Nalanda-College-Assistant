import re

from app.models.chat_message import ChatMessage
from app.models.faq import FAQ
from app.chatbot.nlp_engine import normalize_text


COURSES = {
    "mba", "mca", "btech", "mtech",
    "bca", "bba", "bsc", "msc",
    "be", "me", "bcom", "mcom"
}


def extract_courses(text):

    tokens = normalize_text(text).split()

    return set(tokens) & COURSES


def resolve_context(message, session_id=None):

    analysis = {
        "context_used": False,
        "original_question": message,
        "resolved_question": message,
        "previous_question": None,
        "previous_course": None,
        "previous_category": None,
        "current_course": None,
        "blocked": False,
        "reason": "Independent question"
    }

    normalized = normalize_text(message)

    # Recognize short course-based follow-up questions
    follow_up = re.fullmatch(
        r"(?:(?:and|what about|how about|about)\s+)?([a-z]+)",
        normalized
    )

    if not follow_up:
        return message, analysis

    current_course = follow_up.group(1)

    if current_course not in COURSES:
        return message, analysis

    analysis["current_course"] = current_course.upper()

    # Follow-up without an existing session
    if session_id is None:

        analysis["blocked"] = True
        analysis["reason"] = "No previous conversation context"

        return message, analysis

    # Retrieve the immediately preceding chatbot response
    previous_message = (
        ChatMessage.query
        .filter_by(
            session_id=session_id,
            sender="bot"
        )
        .order_by(ChatMessage.message_id.desc())
        .first()
    )

    if not previous_message or not previous_message.matched_faq:

        analysis["blocked"] = True
        analysis["reason"] = "No previous matched FAQ"

        return message, analysis

    previous_faq = previous_message.matched_faq

    analysis["previous_question"] = previous_faq.question
    analysis["previous_category"] = previous_faq.category

    previous_courses = extract_courses(previous_faq.question)

    if len(previous_courses) != 1:

        analysis["blocked"] = True
        analysis["reason"] = "Previous course context unavailable"

        return message, analysis

    previous_course = next(iter(previous_courses))

    analysis["previous_course"] = previous_course.upper()

    # Reconstruct question using the previous FAQ
    resolved_question = re.sub(
        rf"\b{re.escape(previous_course)}\b",
        current_course.upper(),
        normalize_text(previous_faq.question),
        flags=re.IGNORECASE
    )

    # Confirm that the requested course has an FAQ
    # in the same category
    candidates = FAQ.query.filter_by(
        category=previous_faq.category
    ).all()

    available = any(
        extract_courses(faq.question) == {current_course}
        for faq in candidates
    )

    if not available:

        analysis["blocked"] = True
        analysis["reason"] = "Requested course FAQ unavailable"

        return message, analysis

    analysis["context_used"] = True
    analysis["resolved_question"] = resolved_question
    analysis["reason"] = "Course-based follow-up resolved"

    return resolved_question, analysis
