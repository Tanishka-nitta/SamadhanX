
import re


# ==========================================
# KEYWORD GROUPS
# ==========================================

ACTION_KEYWORDS = [
    "inspected",
    "repaired",
    "replaced",
    "cleaned",
    "restored",
    "installed",
    "removed",
    "completed",
    "visited",
    "examined",
    "resolved",
    "maintenance",
    "action taken",
    "work completed"
]

OUTCOME_KEYWORDS = [
    "working",
    "restored",
    "available",
    "completed",
    "operational",
    "fixed",
    "resolved",
    "cleared",
    "repaired",
    "verified"
]

NEXT_STEP_KEYWORDS = [
    "contact",
    "inform",
    "report",
    "follow up",
    "monitor",
    "visit",
    "helpline",
    "reference number",
    "further assistance"
]


# ==========================================
# TEXT CLEANING
# ==========================================

def clean_response(text: str) -> str:

    if not text:
        return ""

    text = text.strip().lower()

    text = re.sub(r"\s+", " ", text)

    return text


# ==========================================
# CHECK KEYWORD GROUP
# ==========================================

def contains_keywords(text: str, keywords: list) -> list:

    found = []

    for keyword in keywords:

        pattern = (
            r"(?<!\w)"
            + re.escape(keyword)
            + r"(?!\w)"
        )

        if re.search(pattern, text):
            found.append(keyword)

    return found


# ==========================================
# RESOLUTION QUALITY ANALYSIS
# ==========================================

def evaluate_resolution_quality(
    resolution_text: str,
    complaint_description: str = ""
):

    response = clean_response(resolution_text)

    complaint = clean_response(
        complaint_description
    )

    if not response:

        return {
            "success": True,
            "quality_score": 0,
            "quality_label": "Missing Response",
            "is_acceptable": False,
            "word_count": 0,
            "checks": {
                "sufficient_detail": False,
                "action_explained": False,
                "outcome_explained": False,
                "next_steps_provided": False
            },
            "suggestions": [
                "Add a resolution response before marking the complaint complete."
            ]
        }

    words = response.split()
    word_count = len(words)

    # --------------------------------------
    # CHECK RESPONSE CONTENT
    # --------------------------------------

    action_matches = contains_keywords(
        response,
        ACTION_KEYWORDS
    )

    outcome_matches = contains_keywords(
        response,
        OUTCOME_KEYWORDS
    )

    next_step_matches = contains_keywords(
        response,
        NEXT_STEP_KEYWORDS
    )

    sufficient_detail = word_count >= 25

    action_explained = len(action_matches) > 0

    outcome_explained = len(outcome_matches) > 0

    next_steps_provided = len(next_step_matches) > 0

    # --------------------------------------
    # QUALITY SCORE
    # --------------------------------------

    score = 0

    if sufficient_detail:
        score += 25

    if action_explained:
        score += 30

    if outcome_explained:
        score += 30

    if next_steps_provided:
        score += 15

    # --------------------------------------
    # SUGGESTIONS
    # --------------------------------------

    suggestions = []

    if word_count < 25:
        suggestions.append(
            "Provide more details about the work performed."
        )

    if not action_explained:
        suggestions.append(
            "Explain what action was taken to address the complaint."
        )

    if not outcome_explained:
        suggestions.append(
            "Describe the result of the action taken."
        )

    if not next_steps_provided:
        suggestions.append(
            "Provide contact or follow-up information where appropriate."
        )

    # --------------------------------------
    # QUALITY LABEL
    # --------------------------------------

    if score >= 85:
        quality_label = "Excellent"

    elif score >= 65:
        quality_label = "Good"

    elif score >= 40:
        quality_label = "Needs Improvement"

    else:
        quality_label = "Poor"

    is_acceptable = score >= 65

    return {
        "success": True,
        "quality_score": score,
        "quality_label": quality_label,
        "is_acceptable": is_acceptable,
        "word_count": word_count,
        "checks": {
            "sufficient_detail": sufficient_detail,
            "action_explained": action_explained,
            "outcome_explained": outcome_explained,
            "next_steps_provided": next_steps_provided
        },
        "matched_action_keywords": action_matches,
        "matched_outcome_keywords": outcome_matches,
        "matched_next_step_keywords": next_step_matches,
        "complaint_context_provided": bool(complaint),
        "suggestions": suggestions
    }
