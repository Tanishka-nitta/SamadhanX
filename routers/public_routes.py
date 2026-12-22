from fastapi import APIRouter, Request, Depends, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db
from models import Complaint, Department

router = APIRouter()

templates = Jinja2Templates(directory="templates")


@router.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        "public/home.html",
        {"request": request}
    )


@router.get("/about")
def about(request: Request):
    return templates.TemplateResponse(
        "public/about.html",
        {"request": request}
    )


@router.get("/how-it-works")
def how_it_works(request: Request):
    return templates.TemplateResponse(
        "public/how_it_works.html",
        {"request": request}
    )


@router.get("/contact")
def contact(request: Request):
    return templates.TemplateResponse(
        "public/contact.html",
        {"request": request, "message": None}
    )


@router.post("/contact")
def submit_contact(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    message: str = Form(...)
):
    # Demo only: this confirms receipt but does not save or email the message.
    return templates.TemplateResponse(
        "public/contact.html",
        {
            "request": request,
            "message": "Thank you! Your demo message has been received."
        }
    )


@router.get("/track")
def track_complaint(
    request: Request,
    complaint_number: str = None,
    db: Session = Depends(get_db)
):
    complaint = None
    department_name = None
    error = None

    if complaint_number:
        complaint = db.query(Complaint).filter(
            Complaint.complaint_number == complaint_number.strip()
        ).first()

        if complaint:
            if complaint.department_id:
                department = db.query(Department).filter(
                    Department.id == complaint.department_id
                ).first()

                if department:
                    department_name = department.name
        else:
            error = "No complaint was found with this ID. Please check and try again."

    return templates.TemplateResponse(
        "public/track.html",
        {
            "request": request,
            "complaint_number": complaint_number,
            "complaint": complaint,
            "department_name": department_name,
            "error": error
        }
    )