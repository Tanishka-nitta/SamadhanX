from sqlalchemy.orm import Session

from services.language_service import process_language

from services.classification_service import (
    classify_complaint
)

from services.department_routing_service import (
    route_complaint
)

from services.priority_service import (
    determine_priority
)


def analyze_complaint(
    title: str,
    description: str,
    db: Session
) -> dict:

    # STEP 1: Combine complaint information

    complaint_text = (
        title.strip()
        + "\n"
        + description.strip()
    )


    # STEP 2: Detect language and translate

    language_result = process_language(
        complaint_text
    )

    translated_text = language_result[
        "translated_text"
    ]


    # STEP 3: Classify complaint

    classification = classify_complaint(
        translated_text
    )

    # Try original text if no category was identified

    if classification["category"] == "General Grievance":

        original_classification = classify_complaint(
            complaint_text
        )

        if original_classification["confidence"] > 0:

            classification = original_classification


    # STEP 4: Determine complaint priority

    priority_result = determine_priority(
        translated_text + "\n" + complaint_text
    )


    # STEP 5: Find appropriate department

    department_result = route_complaint(
        classification["category"],
        db
    )


    # STEP 6: Check whether manual review is needed

    needs_review = (
        classification["needs_review"]
        or priority_result["needs_review"]
        or not language_result["translation_success"]
        or department_result["department_id"] is None
    )

    department_id = department_result[
        "department_id"
    ]

    routing_status = department_result[
        "routing_status"
    ]

    if needs_review:

        department_id = None

        routing_status = "pending_review"


    # STEP 7: Return complete analysis

    return {

        "original_text": complaint_text,

        "language_code":
            language_result["language_code"],

        "language_name":
            language_result["language_name"],

        "translated_text":
            translated_text,

        "translation_success":
            language_result["translation_success"],

        "category":
            classification["category"],

        "confidence":
            classification["confidence"],

        "matched_keywords":
            classification["matched_keywords"],

        "department_id":
            department_id,

        "department_name":
            department_result["department_name"],

        "routing_status":
            routing_status,

        "priority":
            priority_result["priority"],

        "priority_reason":
            priority_result["reason"],

        "needs_review":
            needs_review
    }