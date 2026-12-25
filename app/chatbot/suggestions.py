from app.models.faq import FAQ


# ==========================================
# GENERATE DYNAMIC FOLLOW-UP SUGGESTIONS
# ==========================================

def get_follow_up_suggestions(matched_faq, limit=3):

    # No matched FAQ
    if matched_faq is None:
        return []

    # Retrieve FAQs from the same category
    related_faqs = (
        FAQ.query
        .filter(
            FAQ.category == matched_faq.category,
            FAQ.faq_id != matched_faq.faq_id
        )
        .order_by(FAQ.faq_id.asc())
        .limit(limit)
        .all()
    )

    # Return suggested questions
    suggestions = [
        faq.question
        for faq in related_faqs
    ]

    return suggestions
