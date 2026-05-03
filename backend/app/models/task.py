import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Column, String, DateTime, JSON
from sqlalchemy.orm import relationship

from app.core.database import Base


class Task(Base):
    __tablename__ = "tasks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    keyword = Column(String(255), nullable=False, index=True)
    platforms = Column(JSON, nullable=False)
    status = Column(String(20), nullable=False, default="pending")  # pending, running, completed, failed
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    raw_data = relationship("RawData", back_populates="task", cascade="all, delete-orphan")
    analysis_result = relationship("AnalysisResult", back_populates="task", uselist=False, cascade="all, delete-orphan")
