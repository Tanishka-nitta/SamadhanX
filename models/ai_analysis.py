
from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from datetime import datetime

from database import Base


class AIAnalysis(Base):
    __tablename__ = "ai_analyses"

    id = Column(Integer, primary_key=True, index=True)

    complaint_id = Column(
        Integer,
        ForeignKey("complaints.id"),
        nullable=False
    )

    detected_language = Column(
        String(50),
        nullable=True
    )

    predicted_category = Column(
        String(100),
        nullable=True
    )

    suggested_department = Column(
        String(150),
        nullable=True
    )

    confidence_score = Column(
        Float,
        nullable=True
    )

    priority_suggestion = Column(
        String(30),
        nullable=True
    )

    summary = Column(
        Text,
        nullable=True
    )

    review_required = Column(
        String(10),
        default="No"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )
