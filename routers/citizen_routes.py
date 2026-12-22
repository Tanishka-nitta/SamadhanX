
import logging
import re
import secrets

from fastapi import (
    APIRouter,
    Depends,
    Form,
    Request,
    HTTPException
)

from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from sqlalchemy.orm import Session

from database import get_db
from models.user import User
from models.complaint import Complaint

from utils.dependencies import get_current_citizen
from services.ai_complaint_service import analyze_complaint


# ==========================================
# CONFIGURATION
# ==========================================

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/citizen",
    tags=["Citizen"]
)

templates = Jinja2Templates(directory="templates")


# ==========================================
# FORM SECURITY - CSRF
# ==========================================

def csrf_token(request: Request):

    if "csrf_token" not in request.session:
        request.session["csrf_token"] = secrets.token_urlsafe(32)

    return request.session["csrf_token"]


def verify_csrf(request: Request, token: str):

    expected = request.session.get("csrf_token", "")

    if not expected or not secrets.compare_digest(expected, token):
        raise HTTPException(
            status_code=403,
            detail="Invalid form request. Please refresh the page."
        )


# ==========================================
# GET CITIZEN'S OWN COMPLAINT
# ==========================================

def get_owned_complaint(
    complaint_id: int,
    user: User,
    db: Session
):

    complaint = db.query(Complaint).filter(
        Complaint.id == complaint_id,
        Complaint.citizen_id == user.id
    ).first()

    if not complaint:
        raise HTTPException(
            status_code=404,
            detail="Complaint not found."
        )

    return complaint


# ==========================================
# CITIZEN DASHBOARD
# ==========================================

@router.get("/dashboard")
def citizen_dashboard(
    request: Request,
    user: User = Depends(get_current_citizen),
    db: Session = Depends(get_db)
):

    complaints = db.query(Complaint).filter(
        Complaint.citizen_id == user.id
    ).order_by(
        Complaint.created_at.desc()
    ).all()

    total = len(complaints)

    pending = sum(
        complaint.status == "pending"
        for complaint in complaints
    )

    in_progress = sum(
        complaint.status in ["in_progress", "reopened"]
        for complaint in complaints
    )

    resolved = sum(
        complaint.status in ["resolved", "closed"]
        for complaint in complaints
    )

    return templates.TemplateResponse(
        request=request,
        name="citizen/dashboard.html",
        context={
            "user": user,
            "total": total,
            "pending": pending,
            "in_progress": in_progress,
            "resolved": resolved,
            "complaints": complaints[:5]
        }
    )


# ==========================================
# SUBMIT COMPLAINT PAGE
# ==========================================

@router.get("/submit-complaint")
def submit_complaint_page(
    request: Request,
    user: User = Depends(get_current_citizen)
):

    return templates.TemplateResponse(
        request=request,
        name="citizen/submit_complaint.html",
        context={
            "user": user,
            "error": None,
            "csrf_token": csrf_token(request)
        }
    )


# ==========================================
# SAVE NEW COMPLAINT
# ==========================================

@router.post("/submit-complaint")
def submit_complaint(
    request: Request,

    title: str = Form(...),
    description: str = Form(...),
    location: str = Form(...),
    token: str = Form(...),

    user: User = Depends(get_current_citizen),
    db: Session = Depends(get_db)
):

    # Verify CSRF token
    verify_csrf(request, token)

    # Clean form values
    title = title.strip()
    description = description.strip()
    location = location.strip()

    # Validate complaint details
    if (
        not 5 <= len(title) <= 150
        or not 10 <= len(description) <= 5000
        or not 3 <= len(location) <= 250
    ):

        return templates.TemplateResponse(
            request=request,
            name="citizen/submit_complaint.html",
            context={
                "user": user,
                "error": "Please enter valid complaint details.",
                "csrf_token": csrf_token(request)
            },
            status_code=400
        )

    # ======================================
    # AI COMPLAINT ANALYSIS
    # ======================================

    analysis = None

    try:

        analysis = analyze_complaint(
            title=title,
            description=description,
            db=db
        )

    except Exception:

        # Do not prevent citizens from submitting
        # complaints if the AI service is unavailable.

        logger.exception(
            "AI complaint analysis failed for citizen ID %s",
            user.id
        )

    # ======================================
    # CREATE NEW COMPLAINT
    # ======================================

    new_complaint = Complaint(
        citizen_id=user.id,
        title=title,
        description=description,
        location=location,
        status="pending"
    )

    # ======================================
    # SAVE AI ANALYSIS FIELDS
    # ======================================

    if analysis:

        analysis_fields = {
            "category": analysis.get("category"),
            "priority": analysis.get("priority"),
            "department_id": analysis.get("department_id"),
            "language": analysis.get("language_code"),
            "translated_text": analysis.get("translated_text"),
            "confidence": analysis.get("confidence"),
            "needs_review": analysis.get("needs_review")
        }

        for field, value in analysis_fields.items():

            # Assign only fields that exist in the model.
            if hasattr(Complaint, field):
                setattr(
                    new_complaint,
                    field,
                    value
                )

    # Add complaint only once
    db.add(new_complaint)

    try:

        db.commit()
        db.refresh(new_complaint)

    except Exception:

        db.rollback()

        logger.exception(
            "Failed to save complaint for citizen ID %s",
            user.id
        )

        return templates.TemplateResponse(
            request=request,
            name="citizen/submit_complaint.html",
            context={
                "user": user,
                "error": "Unable to submit your complaint. Please try again.",
                "csrf_token": csrf_token(request)
            },
            status_code=500
        )

    # Redirect to complaint details
    return RedirectResponse(
        url=f"/citizen/complaint/{new_complaint.id}",
        status_code=303
    )


# ==========================================
# MY COMPLAINTS
# ==========================================

@router.get("/my-complaints")
def my_complaints(
    request: Request,
    user: User = Depends(get_current_citizen),
    db: Session = Depends(get_db)
):

    complaints = db.query(Complaint).filter(
        Complaint.citizen_id == user.id
    ).order_by(
        Complaint.created_at.desc()
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="citizen/my_complaints.html",
        context={
            "user": user,
            "complaints": complaints
        }
    )


# ==========================================
# COMPLAINT DETAILS
# ==========================================

@router.get("/complaint/{complaint_id}")
def complaint_detail(
    complaint_id: int,
    request: Request,
    user: User = Depends(get_current_citizen),
    db: Session = Depends(get_db)
):

    complaint = get_owned_complaint(
        complaint_id,
        user,
        db
    )

    return templates.TemplateResponse(
        request=request,
        name="citizen/complaint_detail.html",
        context={
            "user": user,
            "complaint": complaint,
            "csrf_token": csrf_token(request)
        }
    )


# ==========================================
# CONFIRM RESOLUTION
# ==========================================

@router.post("/complaint/{complaint_id}/confirm")
def confirm_resolution(
    complaint_id: int,
    request: Request,
    token: str = Form(...),
    user: User = Depends(get_current_citizen),
    db: Session = Depends(get_db)
):

    verify_csrf(request, token)

    complaint = get_owned_complaint(
        complaint_id,
        user,
        db
    )

    if complaint.status != "resolved":

        raise HTTPException(
            status_code=400,
            detail="This complaint is not ready for confirmation."
        )

    complaint.status = "closed"

    db.commit()

    return RedirectResponse(
        url=f"/citizen/complaint/{complaint_id}",
        status_code=303
    )


# ==========================================
# REOPEN COMPLAINT
# ==========================================

@router.post("/complaint/{complaint_id}/reopen")
def reopen_complaint(
    complaint_id: int,
    request: Request,
    token: str = Form(...),
    user: User = Depends(get_current_citizen),
    db: Session = Depends(get_db)
):

    verify_csrf(request, token)

    complaint = get_owned_complaint(
        complaint_id,
        user,
        db
    )

    if complaint.status not in ["resolved", "closed"]:

        raise HTTPException(
            status_code=400,
            detail="This complaint cannot be reopened yet."
        )

    complaint.status = "reopened"

    db.commit()

    return RedirectResponse(
        url=f"/citizen/complaint/{complaint_id}",
        status_code=303
    )


# ==========================================
# PROFILE PAGE
# ==========================================

@router.get("/profile")
def citizen_profile(
    request: Request,
    user: User = Depends(get_current_citizen)
):

    return templates.TemplateResponse(
        request=request,
        name="citizen/profile.html",
        context={
            "user": user,
            "success": None,
            "error": None,
            "csrf_token": csrf_token(request)
        }
    )


# ==========================================
# UPDATE PROFILE
# ==========================================

@router.post("/profile")
def update_profile(
    request: Request,

    name: str = Form(...),
    phone: str = Form(""),
    token: str = Form(...),

    user: User = Depends(get_current_citizen),
    db: Session = Depends(get_db)
):

    verify_csrf(request, token)

    name = name.strip()
    phone = phone.strip()

    valid_phone = (
        not phone
        or re.fullmatch(r"\+?\d{7,15}", phone) is not None
    )

    if (
        not 2 <= len(name) <= 150
        or not valid_phone
    ):

        return templates.TemplateResponse(
            request=request,
            name="citizen/profile.html",
            context={
                "user": user,
                "success": None,
                "error": "Please enter valid profile details.",
                "csrf_token": csrf_token(request)
            },
            status_code=400
        )

    user.name = name
    user.phone = phone or None

    try:

        db.commit()
        db.refresh(user)

    except Exception:

        db.rollback()

        logger.exception(
            "Failed to update profile for citizen ID %s",
            user.id
        )

        return templates.TemplateResponse(
            request=request,
            name="citizen/profile.html",
            context={
                "user": user,
                "success": None,
                "error": "Unable to update your profile. Please try again.",
                "csrf_token": csrf_token(request)
            },
            status_code=500
        )

    return templates.TemplateResponse(
        request=request,
        name="citizen/profile.html",
        context={
            "user": user,
            "success": "Your profile has been updated successfully.",
            "error": None,
            "csrf_token": csrf_token(request)
        }
    )
