from sqlalchemy.orm import Session

from models.department import Department


DEPARTMENT_MAPPING = {

    "Roads and Transport":
        "Roads and Transport Department",

    "Water Supply":
        "Water Supply Department",

    "Electricity":
        "Electricity Department",

    "Sanitation":
        "Municipal Sanitation Department",

    "Healthcare":
        "Health Department",

    "Education":
        "Education Department",

    "Public Safety":
        "Police Department",

    "Environment":
        "Environment Department",

    "Housing and Municipal Services":
        "Municipal Administration Department",

    "Public Welfare":
        "Social Welfare Department",

    "General Grievance":
        "General Administration Department"
}


def suggest_department(category: str) -> str:

    return DEPARTMENT_MAPPING.get(
        category,
        "General Administration Department"
    )


def find_department(
    category: str,
    db: Session
):

    department_name = suggest_department(
        category
    )

    department = db.query(Department).filter(
        Department.name == department_name
    ).first()

    return department


def route_complaint(
    category: str,
    db: Session
) -> dict:

    department_name = suggest_department(
        category
    )

    department = find_department(
        category,
        db
    )

    if department:

        return {
            "department_id": department.id,
            "department_name": department.name,
            "routing_status": "assigned"
        }

    return {
        "department_id": None,
        "department_name": department_name,
        "routing_status": "pending_review"
    }