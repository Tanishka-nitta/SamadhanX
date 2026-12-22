
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey
)
from datetime import datetime

from database import Base


class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(Integer, primary_key=True, index=True)

    complaint_number = Column(
        String(50),
        unique=True,
        index=True,
        nullable=False
    )

    citizen_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    title = Column(
        String(250),
        nullable=False
    )

    description = Column(
        Text,
        nullable=False
    )

    original_language = Column(
        String(50),
        nullable=True
    )

    translated_description = Column(
        Text,
        nullable=True
    )

    category = Column(
        String(100),
        nullable=True
    )

    department_id = Column(
        Integer,
        ForeignKey("departments.id"),
        nullable=True
    )

    region_id = Column(
        Integer,
        ForeignKey("regions.id"),
        nullable=True
    )

    assigned_officer_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=True
    )

    location = Column(
        String(300),
        nullable=True
    )

    priority = Column(
        String(30),
        default="Normal"
    )

    status = Column(
        String(50),
        default="Submitted",
        nullable=False
    )

    resolution = Column(
        Text,
        nullable=True
    )

    citizen_feedback = Column(
        String(500),
        nullable=True
    )

    reopened_count = Column(
        Integer,
        default=0
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    resolved_at = Column(
        DateTime,
        nullable=True
    )
