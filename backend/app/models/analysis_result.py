import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class AnalysisResult(Base):
    __tablename__ = "analysis_results"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String(36), ForeignKey("tasks.id"), nullable=False, unique=True, index=True)
    category = Column(String(100), nullable=True)
    hot_topics = Column(JSON, nullable=True)  # 热点列表
    pain_points = Column(JSON, nullable=True)  # 痛点列表
    suggestions = Column(JSON, nullable=True)  # 建议列表
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    task = relationship("Task", back_populates="analysis_result")
