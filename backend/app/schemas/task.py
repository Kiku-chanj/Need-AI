from datetime import datetime
from typing import Optional, Any

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    keyword: str = Field(..., min_length=1, max_length=255, description="搜索关键词")
    platforms: list[str] = Field(..., min_length=1, description="目标平台列表")
    options: dict[str, Any] = Field(default_factory=dict, description="可选参数，如 days, limit")


class TaskResponse(BaseModel):
    task_id: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class TaskStatus(BaseModel):
    task_id: str
    status: str  # pending, running, completed, failed
    progress: dict[str, dict[str, int]] = Field(default_factory=dict)
    # Example: {"xhs": {"collected": 80, "total": 100}, "weibo": {"collected": 150, "total": 200}}


class ErrorResponse(BaseModel):
    code: str
    message: str
    detail: Optional[str] = None
