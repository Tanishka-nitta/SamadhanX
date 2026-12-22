
from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, String
from datetime import datetime

from database import Base


class ComplaintResponse(Base):
    __tablename__ = "complaint_responses"

    id = Column(Integer, primary_key=True, index=True)

    complaint_id = Column(
        Integer,
        ForeignKey("complaints.id"),
        nullable=False
    )

    officer_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    response_text = Column(
        Text,
        nullable=False
    )

    evidence_description = Column(
        String(500),
        nullable=True
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )
