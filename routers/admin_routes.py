
import logging
import secrets

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.complaint import Complaint
from models.department import Department
from utils.dependencies import get_current_user


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/admin",
    tags=["Admin Dashboard"]
)

templates = Jinja2Templates(directory="templates")


# ==========================================
# ADMIN AUTHORIZATION
# ==========================================

def get_current_admin(
    user: User = Depends(get_current_user)
):
    role = getattr(user.role, "value", user.role)

    if str(role).lower() != "admin":
        raise HTTPException(
            status_code=403,
            detail="Access denied. Administrator account required."
        )

    return user


# ==========================================
# CSRF PROTECTION
# ==========================================

def get_csrf_token(request: Request):

    if "csrf_token" not in request.session:
        request.session["csrf_token"] = secrets.token_urlsafe(32)

    return request.session["csrf_token"]


def verify_csrf_token(request: Request, token: str):

    expected = request.session.get("csrf_token", "")

    if not expected or not secrets.compare_digest(expected, token):
        raise HTTPException(
            status_code=403,
            detail="Invalid form request. Please refresh the page."
        )


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@router.get("/dashboard")
def admin_dashboard(
    request: Request,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    complaints = db.query(Complaint).all()
    users = db.query(User).all()
    officers = db.query(User).filter(
        User.role == "officer"
    ).all()
    departments = db.query(Department).all()

    total_complaints = len(complaints)
    total_users = len(users)
    total_officers = len(officers)
    total_departments = len(departments)

    pending = sum(
        complaint.status == "pending"
        for complaint in complaints
    )

    in_progress = sum(
        complaint.status == "in_progress"
        for complaint in complaints
    )

    resolved = sum(
        complaint.status in ["resolved", "closed"]
        for complaint in complaints
    )

    review_count = sum(
        bool(getattr(complaint, "needs_review", False))
        for complaint in complaints
    )

    return templates.TemplateResponse(
        request=request,
        name="admin/dashboard.html",
        context={
            "admin": admin,
            "total_complaints": total_complaints,
            "total_users": total_users,
            "total_officers": total_officers,
            "total_departments": total_departments,
            "pending": pending,
            "in_progress": in_progress,
            "resolved": resolved,
            "review_count": review_count,
            "recent_complaints": complaints[-5:][::-1]
        }
    )


# ==========================================
# MANAGE ALL COMPLAINTS
# ==========================================

@router.get("/manage-complaints")
def manage_complaints(
    request: Request,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    complaints = db.query(Complaint).order_by(
        Complaint.created_at.desc()
    ).all()

    officers = db.query(User).filter(
        User.role == "officer"
    ).all()

    departments = db.query(Department).all()

    return templates.TemplateResponse(
        request=request,
        name="admin/manage_complaints.html",
        context={
            "admin": admin,
            "complaints": complaints,
            "officers": officers,
            "departments": departments,
            "csrf_token": get_csrf_token(request)
        }
    )


# ==========================================
# ASSIGN COMPLAINT TO OFFICER AND DEPARTMENT
# ==========================================

@router.post("/complaint/{complaint_id}/assign")
def assign_complaint(
    complaint_id: int,
    request: Request,

    officer_id: int = Form(...),
    department_id: int = Form(...),
    token: str = Form(...),

    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    verify_csrf_token(request, token)

    complaint = db.query(Complaint).filter(
        Complaint.id == complaint_id
    ).first()

    if not complaint:
        raise HTTPException(
            status_code=404,
            detail="Complaint not found."
        )

    officer = db.query(User).filter(
        User.id == officer_id,
        User.role == "officer"
    ).first()

    if not officer:
        raise HTTPException(
            status_code=400,
            detail="Selected officer does not exist."
        )

    department = db.query(Department).filter(
        Department.id == department_id
    ).first()

    if not department:
        raise HTTPException(
            status_code=400,
            detail="Selected department does not exist."
        )

    complaint.assigned_officer_id = officer.id
    complaint.department_id = department.id

    try:
        db.commit()

    except Exception:
        db.rollback()

        logger.exception(
            "Admin %s failed to assign complaint %s",
            admin.id,
            complaint_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to assign complaint."
        )

    return RedirectResponse(
        url="/admin/manage-complaints",
        status_code=303
    )


# ==========================================
# MANAGE OFFICERS
# ==========================================

@router.get("/manage-officers")
def manage_officers(
    request: Request,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    officers = db.query(User).filter(
        User.role == "officer"
    ).order_by(User.id.desc()).all()

    return templates.TemplateResponse(
        request=request,
        name="admin/manage_officers.html",
        context={
            "admin": admin,
            "officers": officers
        }
    )


# ==========================================
# MANAGE DEPARTMENTS
# ==========================================

@router.get("/manage-departments")
def manage_departments(
    request: Request,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    departments = db.query(Department).order_by(
        Department.id.asc()
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="admin/manage_departments.html",
        context={
            "admin": admin,
            "departments": departments,
            "csrf_token": get_csrf_token(request),
            "error": None
        }
    )


# ==========================================
# ADD DEPARTMENT
# ==========================================

@router.post("/manage-departments/add")
def add_department(
    request: Request,

    name: str = Form(...),
    description: str = Form(""),
    token: str = Form(...),

    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    verify_csrf_token(request, token)

    name = name.strip()
    description = description.strip()

    if not 2 <= len(name) <= 150:
        raise HTTPException(
            status_code=400,
            detail="Department name must contain 2 to 150 characters."
        )

    existing = db.query(Department).filter(
        Department.name.ilike(name)
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="This department already exists."
        )

    department_data = {
        "name": name
    }

    if hasattr(Department, "description"):
        department_data["description"] = description

    try:
        department = Department(**department_data)

        db.add(department)
        db.commit()

    except Exception:
        db.rollback()

        logger.exception(
            "Admin %s failed to add a department",
            admin.id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to add department."
        )

    return RedirectResponse(
        url="/admin/manage-departments",
        status_code=303
    )


# ==========================================
# AI / MANUAL REVIEW COMPLAINTS
# ==========================================

@router.get("/review-complaints")
def review_complaints(
    request: Request,
    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    complaints = db.query(Complaint).filter(
        Complaint.needs_review == True
    ).order_by(
        Complaint.created_at.desc()
    ).all()

    departments = db.query(Department).all()

    return templates.TemplateResponse(
        request=request,
        name="admin/review_complaints.html",
        context={
            "admin": admin,
            "complaints": complaints,
            "departments": departments,
            "csrf_token": get_csrf_token(request)
        }
    )


# ==========================================
# COMPLETE MANUAL REVIEW
# ==========================================

@router.post("/complaint/{complaint_id}/complete-review")
def complete_review(
    complaint_id: int,
    request: Request,

    department_id: int = Form(...),
    token: str = Form(...),

    admin: User = Depends(get_current_admin),
    db: Session = Depends(get_db)
):

    verify_csrf_token(request, token)

    complaint = db.query(Complaint).filter(
        Complaint.id == complaint_id
    ).first()

    if not complaint:
        raise HTTPException(
            status_code=404,
            detail="Complaint not found."
        )

    department = db.query(Department).filter(
        Department.id == department_id
    ).first()

    if not department:
        raise HTTPException(
            status_code=400,
            detail="Selected department does not exist."
        )

    complaint.department_id = department.id

    if hasattr(Complaint, "needs_review"):
        complaint.needs_review = False

    try:
        db.commit()

    except Exception:
        db.rollback()

        logger.exception(
            "Admin %s failed to review complaint %s",
            admin.id,
            complaint_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to complete complaint review."
        )

    return RedirectResponse(
        url="/admin/review-complaints",
        status_code=303
    )
