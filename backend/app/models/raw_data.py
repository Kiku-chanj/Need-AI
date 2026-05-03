import uuid
from datetime import datetime

from sqlalchemy import Column, String, Text, DateTime, Integer, ForeignKey
from sqlalchemy.orm import relationship

from app.core.database import Base


class RawData(Base):
    __tablename__ = "raw_data"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String(36), ForeignKey("tasks.id"), nullable=False, index=True)
    platform = Column(String(20), nullable=False)  # xhs, weibo, github
    content = Column(Text, nullable=False)
    author = Column(String(100), nullable=True)
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0)
    shares = Column(Integer, default=0)  # 转发数
    publish_time = Column(DateTime, nullable=True)
    collected_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    task = relationship("Task", back_populates="raw_data")
