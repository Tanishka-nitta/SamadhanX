import re
import unicodedata


CATEGORY_KEYWORDS = {

    "Roads and Transport": [
        "road", "pothole", "damaged road",
        "traffic", "bus", "highway",
        "road accident", "broken road",
        "రోడ్డు", "గుంతలు",
        "सड़क", "गड्ढे"
    ],

    "Water Supply": [
        "water", "drinking water",
        "water leakage", "pipeline",
        "water shortage", "dirty water",
        "నీరు", "తాగునీరు",
        "पानी", "जल"
    ],

    "Electricity": [
        "electricity", "power cut",
        "streetlight", "street light",
        "power supply", "electric pole",
        "transformer", "electric wire",
        "కరెంట్", "విద్యుత్",
        "बिजली", "स्ट्रीट लाइट"
    ],

    "Sanitation": [
        "garbage", "waste", "drainage",
        "sewage", "dirty street",
        "blocked drain", "overflowing drain",
        "చెత్త", "మురుగు",
        "कचरा", "नाली"
    ],

    "Healthcare": [
        "hospital", "doctor", "medicine",
        "health centre", "health center",
        "medical service", "ambulance",
        "ఆసుపత్రి", "వైద్యం",
        "अस्पताल", "दवा"
    ],

    "Education": [
        "school", "college", "teacher",
        "classroom", "scholarship",
        "education", "student",
        "పాఠశాల", "విద్య",
        "स्कूल", "शिक्षा"
    ],

    "Public Safety": [
        "public safety", "theft",
        "harassment", "unsafe area",
        "police", "security",
        "భద్రత", "పోలీసు",
        "सुरक्षा", "पुलिस"
    ],

    "Environment": [
        "pollution", "air pollution",
        "noise pollution", "tree cutting",
        "industrial waste", "smoke",
        "కాలుష్యం", "చెట్లు",
        "प्रदूषण", "पेड़"
    ],

    "Housing and Municipal Services": [
        "housing", "building",
        "illegal construction",
        "property tax", "municipality",
        "public park", "encroachment",
        "ఇల్లు", "మున్సిపాలిటీ",
        "आवास", "नगरपालिका"
    ],

    "Public Welfare": [
        "pension", "ration card",
        "ration", "government scheme",
        "beneficiary", "financial assistance",
        "పింఛను", "రేషన్",
        "पेंशन", "राशन"
    ]
}


def normalize_text(text: str) -> str:

    return unicodedata.normalize(
        "NFKC",
        text
    ).casefold().strip()


def keyword_matches(text, keyword):

    keyword = normalize_text(keyword)

    if keyword.isascii():

        pattern = (
            r"(?<!\w)"
            + re.escape(keyword)
            + r"(?!\w)"
        )

        return bool(re.search(pattern, text))

    return keyword in text


def classify_complaint(text: str) -> dict:

    text = normalize_text(text)

    category_scores = {}

    matched_keywords = {}

    for category, keywords in CATEGORY_KEYWORDS.items():

        matches = [
            keyword
            for keyword in keywords
            if keyword_matches(text, keyword)
        ]

        score = sum(
            2 if " " in keyword else 1
            for keyword in matches
        )

        category_scores[category] = score

        matched_keywords[category] = matches

    ranked_categories = sorted(
        category_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    best_category, best_score = ranked_categories[0]

    if best_score == 0:

        return {
            "category": "General Grievance",
            "confidence": 0.0,
            "matched_keywords": [],
            "needs_review": True
        }

    total_score = sum(category_scores.values())

    confidence = round(
        best_score / total_score,
        2
    )

    second_score = ranked_categories[1][1]

    needs_review = (
        best_score < 2
        or confidence < 0.60
        or best_score == second_score
    )

    return {
        "category": best_category,
        "confidence": confidence,
        "matched_keywords": matched_keywords[best_category],
        "needs_review": needs_review
    }