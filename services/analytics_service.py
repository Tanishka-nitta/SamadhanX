
from collections import Counter, defaultdict

from sqlalchemy.orm import Session

from models.complaint import Complaint
from models.department import Department


# ==========================================
# SAFE TEXT HELPER
# ==========================================

def safe_text(value):

    if value is None:
        return "Unknown"

    value = str(value).strip()

    return value if value else "Unknown"


# ==========================================
# GET ALL COMPLAINTS
# ==========================================

def get_all_complaints(db: Session):

    return db.query(Complaint).all()


# ==========================================
# GENERAL COMPLAINT ANALYTICS
# ==========================================

def generate_admin_analytics(db: Session):

    complaints = get_all_complaints(db)

    total = len(complaints)

    status_counts = Counter()
    category_counts = Counter()
    location_counts = Counter()
    department_counts = Counter()

    priority_counts = Counter()

    for complaint in complaints:

        status = safe_text(
            getattr(complaint, "status", None)
        ).lower()

        category = safe_text(
            getattr(complaint, "category", None)
        )

        location = safe_text(
            getattr(complaint, "location", None)
        )

        priority = safe_text(
            getattr(complaint, "priority", None)
        )

        department_id = getattr(
            complaint,
            "department_id",
            None
        )

        status_counts[status] += 1
        category_counts[category] += 1
        location_counts[location] += 1
        priority_counts[priority] += 1

        if department_id is not None:
            department_counts[department_id] += 1
        else:
            department_counts["unassigned"] += 1

    resolved = (
        status_counts["resolved"]
        + status_counts["closed"]
    )

    pending = status_counts["pending"]

    in_progress = status_counts["in_progress"]

    review_count = sum(
        bool(getattr(complaint, "needs_review", False))
        for complaint in complaints
    )

    resolution_rate = (
        round((resolved / total) * 100, 2)
        if total else 0
    )

    return {
        "total_complaints": total,
        "pending": pending,
        "in_progress": in_progress,
        "resolved": resolved,
        "review_required": review_count,
        "resolution_rate": resolution_rate,

        "status_breakdown": dict(status_counts),
        "category_breakdown": dict(category_counts),
        "location_breakdown": dict(location_counts),
        "priority_breakdown": dict(priority_counts),
        "department_breakdown": dict(department_counts)
    }


# ==========================================
# DEPARTMENT-WISE ANALYTICS
# ==========================================

def get_department_analytics(db: Session):

    departments = db.query(Department).all()

    complaints = get_all_complaints(db)

    result = []

    for department in departments:

        department_complaints = [
            complaint
            for complaint in complaints
            if getattr(
                complaint,
                "department_id",
                None
            ) == department.id
        ]

        total = len(department_complaints)

        resolved = sum(
            complaint.status in ["resolved", "closed"]
            for complaint in department_complaints
        )

        pending = sum(
            complaint.status == "pending"
            for complaint in department_complaints
        )

        in_progress = sum(
            complaint.status == "in_progress"
            for complaint in department_complaints
        )

        result.append({
            "department_id": department.id,
            "department_name": department.name,
            "total_complaints": total,
            "resolved": resolved,
            "pending": pending,
            "in_progress": in_progress
        })

    return result


# ==========================================
# RECURRING PROBLEMS BY LOCATION
# ==========================================

def get_recurring_issues_by_area(
    db: Session,
    min_reports: int = 3
):

    if min_reports < 1:
        raise ValueError("min_reports must be at least 1.")

    complaints = get_all_complaints(db)

    area_data = defaultdict(Counter)

    for complaint in complaints:

        location = safe_text(
            getattr(complaint, "location", None)
        )

        category = safe_text(
            getattr(complaint, "category", None)
        )

        if location == "Unknown":
            continue

        area_data[location][category] += 1

    recurring_areas = []

    for location, categories in area_data.items():

        total_reports = sum(categories.values())

        if total_reports < min_reports:
            continue

        recurring_areas.append({
            "location": location,
            "total_reports": total_reports,
            "recurring_categories": [
                {
                    "category": category,
                    "count": count
                }
                for category, count in categories.most_common()
            ]
        })

    recurring_areas.sort(
        key=lambda item: item["total_reports"],
        reverse=True
    )

    return recurring_areas


# ==========================================
# MOST COMMON COMPLAINT CATEGORIES
# ==========================================

def get_common_complaint_categories(
    db: Session,
    limit: int = 10
):

    if limit < 1:
        raise ValueError("limit must be at least 1.")

    complaints = get_all_complaints(db)

    category_counts = Counter()

    for complaint in complaints:

        category = safe_text(
            getattr(complaint, "category", None)
        )

        category_counts[category] += 1

    return [
        {
            "category": category,
            "count": count
        }
        for category, count in category_counts.most_common(limit)
    ]


# ==========================================
# UNASSIGNED COMPLAINTS
# ==========================================

def get_unassigned_complaints(db: Session):

    complaints = get_all_complaints(db)

    return [
        complaint
        for complaint in complaints
        if getattr(
            complaint,
            "assigned_officer_id",
            None
        ) is None
    ]
