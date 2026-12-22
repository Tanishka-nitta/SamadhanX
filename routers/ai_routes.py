from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from pydantic import BaseModel, Field

from sqlalchemy.orm import Session

from database import get_db

from models.user import User

from utils.dependencies import get_current_user

from services.ai_complaint_service import (
    analyze_complaint
)


router = APIRouter(
    prefix="/ai",
    tags=["Complaint Intelligence"]
)


class ComplaintAnalysisRequest(BaseModel):

    title: str = Field(
        min_length=5,
        max_length=150
    )

    description: str = Field(
        min_length=10,
        max_length=5000
    )


@router.post("/analyze")
def analyze_complaint_api(

    complaint: ComplaintAnalysisRequest,

    user: User = Depends(get_current_user),

    db: Session = Depends(get_db)

):

    if user.role not in [
        "citizen",
        "officer",
        "admin"
    ]:

        raise HTTPException(
            status_code=403,
            detail="Access denied."
        )

    result = analyze_complaint(

        title=complaint.title,

        description=complaint.description,

        db=db
    )

    return {
        "success": True,
        "message": "Complaint analyzed successfully.",
        "analysis": result
    }