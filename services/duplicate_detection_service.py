
import re
import logging

from difflib import SequenceMatcher
from sqlalchemy.orm import Session

from models.complaint import Complaint


logger = logging.getLogger(__name__)


# ==========================================
# TEXT NORMALIZATION
# ==========================================

def normalize_text(text: str) -> str:

    if not text:
        return ""

    text = text.lower().strip()

    text = re.sub(r"[^a-z0-9\s]", " ", text)

    text = re.sub(r"\s+", " ", text)

    return text


# ==========================================
# TOKEN SIMILARITY
# ==========================================

def calculate_token_similarity(text1: str, text2: str) -> float:

    words1 = set(normalize_text(text1).split())
    words2 = set(normalize_text(text2).split())

    if not words1 or not words2:
        return 0.0

    intersection = words1.intersection(words2)
    union = words1.union(words2)

    return len(intersection) / len(union)


# ==========================================
# SEQUENCE SIMILARITY
# ==========================================

def calculate_sequence_similarity(text1: str, text2: str) -> float:

    text1 = normalize_text(text1)
    text2 = normalize_text(text2)

    if not text1 or not text2:
        return 0.0

    return SequenceMatcher(
        None,
        text1,
        text2
    ).ratio()


# ==========================================
# COMBINED SIMILARITY SCORE
# ==========================================

def calculate_similarity(text1: str, text2: str) -> float:

    token_score = calculate_token_similarity(
        text1,
        text2
    )

    sequence_score = calculate_sequence_similarity(
        text1,
        text2
    )

    score = (
        token_score * 0.6
        + sequence_score * 0.4
    )

    return round(score, 3)


# ==========================================
# DUPLICATE COMPLAINT DETECTION
# ==========================================

def detect_duplicates(
    title: str,
    description: str,
    location: str,
    category: str,
    db: Session,
    exclude_complaint_id: int = None,
    threshold: float = 0.65,
    limit: int = 10
):

    if not title.strip() or not description.strip():
        return {
            "has_duplicates": False,
            "total_matches": 0,
            "matches": []
        }

    if not 0.0 <= threshold <= 1.0:
        raise ValueError("Threshold must be between 0 and 1.")

    # Get recent complaints for comparison.
    query = db.query(Complaint).order_by(
        Complaint.created_at.desc()
    )

    existing_complaints = query.limit(500).all()

    matches = []

    new_text = f"{title} {description}"

    normalized_location = normalize_text(location)
    normalized_category = normalize_text(category)

    for complaint in existing_complaints:

        if (
            exclude_complaint_id is not None
            and complaint.id == exclude_complaint_id
        ):
            continue

        existing_text = (
            f"{complaint.title or ''} "
            f"{complaint.description or ''}"
        )

        similarity = calculate_similarity(
            new_text,
            existing_text
        )

        existing_location = normalize_text(
            getattr(complaint, "location", "") or ""
        )

        existing_category = normalize_text(
            getattr(complaint, "category", "") or ""
        )

        same_location = (
            bool(normalized_location)
            and normalized_location == existing_location
        )

        same_category = (
            bool(normalized_category)
            and normalized_category == existing_category
        )

        # Increase confidence only when the complaint
        # also shares its location or category.
        adjusted_score = similarity

        if same_location:
            adjusted_score += 0.10

        if same_category:
            adjusted_score += 0.05

        adjusted_score = min(adjusted_score, 1.0)

        if adjusted_score >= threshold:

            reasons = []

            if similarity >= threshold:
                reasons.append("Similar complaint text")

            if same_location:
                reasons.append("Same location")

            if same_category:
                reasons.append("Same category")

            matches.append({
                "complaint_id": complaint.id,
                "title": complaint.title,
                "location": getattr(
                    complaint,
                    "location",
                    None
                ),
                "category": getattr(
                    complaint,
                    "category",
                    None
                ),
                "status": complaint.status,
                "similarity_score": round(adjusted_score, 3),
                "reasons": reasons
            })

    matches.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    matches = matches[:limit]

    return {
        "has_duplicates": len(matches) > 0,
        "total_matches": len(matches),
        "matches": matches
    }


# ==========================================
# CHECK AN EXISTING COMPLAINT
# ==========================================

def check_complaint_duplicates(
    complaint_id: int,
    db: Session,
    threshold: float = 0.65
):

    complaint = db.query(Complaint).filter(
        Complaint.id == complaint_id
    ).first()

    if not complaint:
        return {
            "success": False,
            "message": "Complaint not found.",
            "has_duplicates": False,
            "matches": []
        }

    result = detect_duplicates(
        title=complaint.title or "",
        description=complaint.description or "",
        location=getattr(complaint, "location", "") or "",
        category=getattr(complaint, "category", "") or "",
        db=db,
        exclude_complaint_id=complaint.id,
        threshold=threshold
    )

    result["success"] = True
    result["complaint_id"] = complaint.id

    return result
