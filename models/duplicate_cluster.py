
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from datetime import datetime

from database import Base


class DuplicateCluster(Base):
    __tablename__ = "duplicate_clusters"

    id = Column(Integer, primary_key=True, index=True)

    cluster_code = Column(
        String(50),
        nullable=False,
        index=True
    )

    complaint_id = Column(
        Integer,
        ForeignKey("complaints.id"),
        nullable=False
    )

    similarity_score = Column(
        Float,
        nullable=True
    )

    review_status = Column(
        String(30),
        default="Pending"
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow
    )
