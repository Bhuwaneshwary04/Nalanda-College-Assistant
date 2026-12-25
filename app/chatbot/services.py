import re

from app.models.faq import FAQ

from app.chatbot.nlp_engine import (
    analyze_text,
    find_best_match_with_analysis
)


# ==========================================
# 1. NORMALIZE QUESTIONS
# ==========================================

def normalize_question(question):

    question = question.casefold()

    # Remove punctuation
    question = re.sub(r"[^\w\s]", "", question)

    # Remove extra spaces
    question = " ".join(question.split())

    return question


# ==========================================
# 2. FIND FAQ WITH DETAILED NLP ANALYSIS
# ==========================================

def find_matching_faq_with_analysis(student_question):

    normalized_student_question = normalize_question(
        student_question
    )

    # Handle empty questions

    if not normalized_student_question:

        analysis = analyze_text(student_question)

        analysis.update({
            "matching_method": "None",
            "matched": False,
            "matched_faq_id": None,
            "closest_question": None,
            "similarity_score": None,
            "reason": "Empty question"
        })

        return None, analysis

    # Retrieve all FAQs from SQLite

    faqs = FAQ.query.all()

    faq_entries = []

    # ======================================
    # PRIORITY 1: EXACT MATCHING
    # ======================================

    for faq in faqs:

        # Main FAQ question

        questions = [faq.question]

        # Alternative questions

        variants = (
            faq.question_variants or ""
        ).splitlines()

        questions.extend(variants)

        for question in questions:

            question = question.strip()

            if not question:
                continue

            normalized_question = normalize_question(
                question
            )

            # Check exact match

            if (
                normalized_student_question
                == normalized_question
            ):

                analysis = {
                    "original_text": student_question,
                    "normalized_text": normalized_student_question,
                    "matching_method": "Exact Match",
                    "closest_question": question,
                    "closest_faq_id": faq.faq_id,
                    "matched_faq_id": faq.faq_id,
                    "similarity_score": None,
                    "second_best_score": None,
                    "score_difference": None,
                    "similarity_threshold": None,
                    "ambiguity_margin": None,
                    "matched": True,
                    "reason": "Exact FAQ question matched"
                }

                return faq, analysis

            # Prepare question for NLP matching

            faq_entries.append({
                "faq_id": faq.faq_id,
                "question": question
            })

    # ======================================
    # PRIORITY 2: INTELLIGENT NLP MATCHING
    # ======================================

    analysis = find_best_match_with_analysis(
        student_question,
        faq_entries
    )

    matched_faq_id = analysis["matched_faq_id"]

    # No reliable match found

    if matched_faq_id is None:

        return None, analysis

    # Retrieve the matched FAQ object

    for faq in faqs:

        if faq.faq_id == matched_faq_id:

            return faq, analysis

    analysis["matched"] = False
    analysis["matched_faq_id"] = None
    analysis["reason"] = "Matched FAQ not found"

    return None, analysis


# ==========================================
# 3. PRESERVE EXISTING API COMPATIBILITY
# ==========================================

def find_matching_faq(student_question):

    faq, analysis = find_matching_faq_with_analysis(
        student_question
    )

    return faq