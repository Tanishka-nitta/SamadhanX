import re


URGENT_KEYWORDS = [

    "immediate danger",
    "life threatening",
    "medical emergency",
    "building collapse",
    "gas leak",
    "live electric wire",
    "severe flooding",
    "fire emergency",
    "ప్రాణాపాయం",
    "అత్యవసరం",
    "आपातकाल",
    "जान का खतरा"
]


HIGH_PRIORITY_KEYWORDS = [

    "no drinking water",
    "contaminated water",
    "sewage overflow",
    "major leakage",
    "power outage",
    "blocked road",
    "hospital unavailable",
    "unsafe road",
    "తాగునీరు లేదు",
    "पानी नहीं"
]


MEDIUM_PRIORITY_KEYWORDS = [

    "garbage",
    "pothole",
    "streetlight",
    "drainage",
    "water leakage",
    "broken road",
    "delay",
    "not working",
    "చెత్త",
    "कचरा"
]


def contains_keyword(text, keyword):

    if keyword.isascii():

        return bool(
            re.search(
                r"(?<!\w)"
                + re.escape(keyword)
                + r"(?!\w)",
                text
            )
        )

    return keyword in text


def determine_priority(text: str) -> dict:

    text = text.casefold()

    for keyword in URGENT_KEYWORDS:

        if contains_keyword(text, keyword):

            return {
                "priority": "urgent",
                "reason": "Possible immediate safety concern.",
                "needs_review": True
            }

    for keyword in HIGH_PRIORITY_KEYWORDS:

        if contains_keyword(text, keyword):

            return {
                "priority": "high",
                "reason": "Important public service issue.",
                "needs_review": True
            }

    for keyword in MEDIUM_PRIORITY_KEYWORDS:

        if contains_keyword(text, keyword):

            return {
                "priority": "medium",
                "reason": "Public service issue requiring attention.",
                "needs_review": False
            }

    return {
        "priority": "low",
        "reason": "Routine public grievance.",
        "needs_review": True
    }