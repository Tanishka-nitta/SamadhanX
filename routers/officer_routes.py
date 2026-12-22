
import logging
import secrets

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.complaint import Complaint
from utils.dependencies import get_current_user


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/officer",
    tags=["Officer Dashboard"]
)

templates = Jinja2Templates(directory="templates")


# ==========================================
# OFFICER AUTHORIZATION
# ==========================================

def get_current_officer(
    user: User = Depends(get_current_user)
):
    role = getattr(user.role, "value", user.role)

    if str(role).lower() != "officer":
        raise HTTPException(
            status_code=403,
            detail="Access denied. Officer account required."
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
# GET COMPLAINTS ASSIGNED TO THIS OFFICER
# ==========================================

def get_officer_complaints(
    officer: User,
    db: Session
):

    if not hasattr(Complaint, "assigned_officer_id"):
        raise HTTPException(
            status_code=500,
            detail="Complaint model is missing assigned_officer_id."
        )

    return db.query(Complaint).filter(
        Complaint.assigned_officer_id == officer.id
    ).order_by(
        Complaint.created_at.desc()
    ).all()


# ==========================================
# GET ONE ASSIGNED COMPLAINT
# ==========================================

def get_assigned_complaint(
    complaint_id: int,
    officer: User,
    db: Session
):

    complaint = db.query(Complaint).filter(
        Complaint.id == complaint_id,
        Complaint.assigned_officer_id == officer.id
    ).first()

    if not complaint:
        raise HTTPException(
            status_code=404,
            detail="Complaint not found or not assigned to you."
        )

    return complaint


# ==========================================
# OFFICER DASHBOARD
# ==========================================

@router.get("/dashboard")
def officer_dashboard(
    request: Request,
    officer: User = Depends(get_current_officer),
    db: Session = Depends(get_db)
):

    complaints = get_officer_complaints(
        officer,
        db
    )

    total = len(complaints)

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

    return templates.TemplateResponse(
        request=request,
        name="officer/dashboard.html",
        context={
            "request": request,
            "officer": officer,
            "complaints": complaints[:5],
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "resolved": resolved,
            "csrf_token": get_csrf_token(request)
        }
    )


# ==========================================
# ALL ASSIGNED COMPLAINTS
# ==========================================

@router.get("/assigned-complaints")
def assigned_complaints(
    request: Request,
    officer: User = Depends(get_current_officer),
    db: Session = Depends(get_db)
):

    complaints = get_officer_complaints(
        officer,
        db
    )

    return templates.TemplateResponse(
        request=request,
        name="officer/assigned_complaints.html",
        context={
            "request": request,
            "officer": officer,
            "complaints": complaints
        }
    )


# ==========================================
# COMPLAINT DETAILS
# ==========================================

@router.get("/complaint/{complaint_id}")
def officer_complaint_detail(
    complaint_id: int,
    request: Request,
    officer: User = Depends(get_current_officer),
    db: Session = Depends(get_db)
):

    complaint = get_assigned_complaint(
        complaint_id,
        officer,
        db
    )

    return templates.TemplateResponse(
        request=request,
        name="officer/complaint_detail.html",
        context={
            "request": request,
            "officer": officer,
            "complaint": complaint,
            "csrf_token": get_csrf_token(request)
        }
    )


# ==========================================
# UPDATE STATUS PAGE
# ==========================================

@router.get("/complaint/{complaint_id}/update")
def update_status_page(
    complaint_id: int,
    request: Request,
    officer: User = Depends(get_current_officer),
    db: Session = Depends(get_db)
):

    complaint = get_assigned_complaint(
        complaint_id,
        officer,
        db
    )

    return templates.TemplateResponse(
        request=request,
        name="officer/update_status.html",
        context={
            "request": request,
            "officer": officer,
            "complaint": complaint,
            "csrf_token": get_csrf_token(request),
            "error": None
        }
    )


# ==========================================
# SAVE STATUS UPDATE
# ==========================================

@router.post("/complaint/{complaint_id}/update")
def update_complaint_status(
    complaint_id: int,
    request: Request,

    status: str = Form(...),
    remarks: str = Form(""),
    token: str = Form(...),

    officer: User = Depends(get_current_officer),
    db: Session = Depends(get_db)
):

    verify_csrf_token(request, token)

    complaint = get_assigned_complaint(
        complaint_id,
        officer,
        db
    )

    allowed_statuses = [
        "pending",
        "in_progress",
        "resolved"
    ]

    status = status.strip().lower()
    remarks = remarks.strip()

    if status not in allowed_statuses:

        raise HTTPException(
            status_code=400,
            detail="Invalid complaint status."
        )

    if len(remarks) > 2000:

        raise HTTPException(
            status_code=400,
            detail="Remarks cannot exceed 2000 characters."
        )

    # Update complaint status
    complaint.status = status

    # Save remarks if your Complaint model supports this field.
    if remarks and hasattr(Complaint, "officer_remarks"):
        complaint.officer_remarks = remarks

    try:

        db.commit()
        db.refresh(complaint)

    except Exception:

        db.rollback()

        logger.exception(
            "Officer %s failed to update complaint %s",
            officer.id,
            complaint_id
        )

        raise HTTPException(
            status_code=500,
            detail="Unable to update complaint. Please try again."
        )

    return RedirectResponse(
        url=f"/officer/complaint/{complaint_id}",
        status_code=303
    )
