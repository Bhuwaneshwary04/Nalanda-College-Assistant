import re

from difflib import get_close_matches
from nltk.stem import SnowballStemmer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ==========================================
# 1. NLP CONFIGURATION
# ==========================================

stemmer = SnowballStemmer("english")

SIMILARITY_THRESHOLD = 0.65
AMBIGUITY_MARGIN = 0.10


# ==========================================
# 2. STOP WORDS
# ==========================================

STOP_WORDS = {
    "a", "an", "the", "is", "are", "am",
    "was", "were", "be", "been", "being",
    "i", "me", "my", "you", "your",
    "we", "our", "they", "their",
    "please", "kindly", "tell", "give",
    "do", "does", "did", "can", "could",
    "would", "should", "about", "of",
    "to", "for", "in", "on", "at",
    "and", "what", "which", "there"
}


# ==========================================
# 3. SYNONYM MAPPING
# ==========================================

SYNONYMS = {
    "fees": "fee",
    "cost": "fee",
    "price": "fee",
    "charges": "fee",
    "tuition": "fee",

    "program": "course",
    "programs": "course",
    "programme": "course",
    "programmes": "course",

    "dormitory": "hostel",
    "accommodation": "hostel",

    "laboratory": "lab",
    "laboratories": "lab",

    "bus": "transport",
    "buses": "transport",

    "scholarships": "scholarship",

    "recruitment": "placement",
    "placements": "placement",

    "telephone": "phone",
    "mobile": "phone",

    "timetable": "schedule"
}


# ==========================================
# 4. TEXT NORMALIZATION
# ==========================================

def normalize_text(text):

    text = text.casefold()

    # Standardize course names
    text = re.sub(r"\bb\.?\s?tech\b", "btech", text)
    text = re.sub(r"\bm\.?\s?tech\b", "mtech", text)
    text = re.sub(r"\bm\.?\s?b\.?\s?a\b", "mba", text)
    text = re.sub(r"\bm\.?\s?c\.?\s?a\b", "mca", text)

    # Remove punctuation
    text = re.sub(r"[^\w\s]", " ", text)

    # Remove extra spaces
    text = " ".join(text.split())

    return text


# ==========================================
# 5. TOKENIZATION
# ==========================================

def tokenize(text):

    normalized_text = normalize_text(text)

    return normalized_text.split()


# ==========================================
# 6. BUILD VOCABULARY
# ==========================================

def build_vocabulary(questions):

    vocabulary = set()

    for question in questions:

        vocabulary.update(tokenize(question))

    vocabulary.update(SYNONYMS.keys())
    vocabulary.update(SYNONYMS.values())

    return vocabulary


# ==========================================
# 7. SPELLING CORRECTION
# ==========================================

COMMON_MISSPELLINGS = {
    "hostal": "hostel",
    "hostle": "hostel",
    "admision": "admission",
    "addmission": "admission",
    "admisson": "admission",
    "placment": "placement",
    "placemnt": "placement",
    "scholorship": "scholarship",
    "scholarshp": "scholarship",
    "libary": "library",
    "libray": "library",
    "facilty": "facility",
    "facilites": "facilities",
    "eligibilty": "eligibility",
    "examintion": "examination",
    "collage": "college"
}


def correct_spelling(word, vocabulary):

    corrected = COMMON_MISSPELLINGS.get(word)

    if (
        word not in vocabulary
        and corrected in vocabulary
    ):
        return corrected


    if (
        word in vocabulary
        or word in STOP_WORDS
        or len(word) < 5
        or any(char.isdigit() for char in word)
    ):

        return word

    candidates = [
        candidate
        for candidate in vocabulary
        if candidate[0] == word[0]
        and abs(len(candidate) - len(word)) <= 1
    ]

    matches = get_close_matches(
        word,
        sorted(candidates),
        n=1,
        cutoff=0.85
    )

    if matches:
        return matches[0]

    return word


# ==========================================
# 8. TEXT PREPROCESSING
# ==========================================

def analyze_text(text, vocabulary=None):

    normalized = normalize_text(text)

    tokens = tokenize(text)

    filtered_tokens = []

    removed_stop_words = []

    corrected_tokens = []

    spelling_corrections = []

    synonym_tokens = []

    synonym_replacements = []

    stemmed_tokens = []

    for word in tokens:

        # Stop-word removal

        if word in STOP_WORDS:

            removed_stop_words.append(word)

            continue

        filtered_tokens.append(word)

        # Spelling correction

        original_word = word

        if vocabulary is not None:

            word = correct_spelling(
                word,
                vocabulary
            )

        if original_word != word:

            spelling_corrections.append({
                "original": original_word,
                "corrected": word
            })

        corrected_tokens.append(word)

        # Synonym mapping

        original_word = word

        word = SYNONYMS.get(word, word)

        if original_word != word:

            synonym_replacements.append({
                "original": original_word,
                "replacement": word
            })

        synonym_tokens.append(word)

        # Stemming

        stemmed_word = stemmer.stem(word)

        stemmed_tokens.append(stemmed_word)

    return {
        "original_text": text,
        "normalized_text": normalized,
        "tokens": tokens,
        "removed_stop_words": removed_stop_words,
        "filtered_tokens": filtered_tokens,
        "spelling_corrections": spelling_corrections,
        "corrected_tokens": corrected_tokens,
        "synonym_replacements": synonym_replacements,
        "synonym_tokens": synonym_tokens,
        "stemmed_tokens": stemmed_tokens,
        "processed_text": " ".join(stemmed_tokens)
    }


# Preserve the existing preprocessing function

def preprocess_text(text, vocabulary=None):

    analysis = analyze_text(text, vocabulary)

    return analysis["processed_text"]


# ==========================================
# 9. TF-IDF AND COSINE SIMILARITY
# ==========================================

# Detect negative expressions in questions
def has_negation(text):

    text = text.casefold().replace("’", "'")

    if re.search(r"\b\w+n't\b", text):
        return True

    negative_words = {
        "not", "no", "never", "without",
        "cannot", "unavailable", "unable"
    }

    return bool(
        set(tokenize(text)) & negative_words
    )


def find_best_match_with_analysis(
    student_question, faq_entries
):

    questions = [
        entry["question"]
        for entry in faq_entries
    ]

    vocabulary = build_vocabulary(questions)

    analysis = analyze_text(
        student_question,
        vocabulary
    )

    analysis.update({
        "matching_method": "TF-IDF + Cosine Similarity",
        "similarity_threshold": SIMILARITY_THRESHOLD,
        "ambiguity_margin": AMBIGUITY_MARGIN,
        "closest_question": None,
        "closest_faq_id": None,
        "matched_faq_id": None,
        "similarity_score": None,
        "second_best_score": None,
        "score_difference": None,
        "matched": False,
        "reason": None
    })

    # Check whether FAQs exist

    if not faq_entries:

        analysis["reason"] = "No FAQs available"

        return analysis

    # Preprocess FAQ questions

    processed_questions = [
        preprocess_text(question)
        for question in questions
    ]

    processed_student_question = analysis[
        "processed_text"
    ]

    if not processed_student_question:

        analysis["reason"] = "No meaningful words"

        return analysis

    if not any(processed_questions):

        analysis["reason"] = "No searchable FAQ text"

        return analysis

    # TF-IDF vectorization

    vectorizer = TfidfVectorizer(
        ngram_range=(1, 2),
        token_pattern=r"(?u)\b\w+\b"
    )

    faq_vectors = vectorizer.fit_transform(
        processed_questions
    )

    student_vector = vectorizer.transform(
        [processed_student_question]
    )

    # Cosine similarity

    scores = cosine_similarity(
        student_vector,
        faq_vectors
    )[0]

    faq_scores = {}

    faq_questions = {}

    for entry, score in zip(faq_entries, scores):

        # Preserve negation compatibility check

        if has_negation(student_question) != has_negation(
            entry["question"]
        ):
            continue

        faq_id = entry["faq_id"]

        score = float(score)

        if (
            faq_id not in faq_scores
            or score > faq_scores[faq_id]
        ):

            faq_scores[faq_id] = score

            faq_questions[faq_id] = entry["question"]

    if not faq_scores:

        analysis["reason"] = "No negation-compatible FAQ"

        return analysis

    # Rank distinct FAQs

    ranked_matches = sorted(
        faq_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    best_faq_id, best_score = ranked_matches[0]

    analysis["closest_faq_id"] = best_faq_id

    analysis["closest_question"] = faq_questions[
        best_faq_id
    ]

    analysis["similarity_score"] = best_score

    if len(ranked_matches) > 1:

        second_score = ranked_matches[1][1]

        analysis["second_best_score"] = second_score

        analysis["score_difference"] = (
            best_score - second_score
        )

    # Reject weak matches

    if best_score < SIMILARITY_THRESHOLD:

        analysis["reason"] = "Similarity below threshold"

        return analysis

    # Reject ambiguous matches

    if len(ranked_matches) > 1:

        if (
            analysis["score_difference"]
            < AMBIGUITY_MARGIN
        ):

            analysis["reason"] = "Ambiguous FAQ match"

            return analysis

    # Accept reliable match

    analysis["matched"] = True

    analysis["matched_faq_id"] = best_faq_id

    analysis["reason"] = "Reliable FAQ match"

    return analysis


# Preserve compatibility with the existing FAQ service

def find_best_match(student_question, faq_entries):

    analysis = find_best_match_with_analysis(
        student_question,
        faq_entries
    )

    return (
        analysis["matched_faq_id"],
        analysis["similarity_score"] or 0.0
    )
