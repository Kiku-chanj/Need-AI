from datetime import datetime
from typing import Optional, Any

from pydantic import BaseModel, Field


class HotTopic(BaseModel):
    title: str = Field(..., description="热点标题")
    heat_score: int = Field(..., ge=0, le=100, description="热度分 0-100")
    heat_level: str = Field(..., description="热度等级：高/中/低")
    evidence_count: int = Field(..., ge=0, description="证据数量")
    examples: list[str] = Field(default_factory=list, description="原始数据示例")


class HotCategory(BaseModel):
    name: str = Field(..., description="分类名称")
    hot_topics: list[HotTopic] = Field(default_factory=list, description="热点列表")


class Summary(BaseModel):
    total_posts: int = Field(..., ge=0, description="总帖子数")
    hot_categories: list[HotCategory] = Field(default_factory=list, description="热点分类列表")


class PainPoint(BaseModel):
    title: str = Field(..., description="痛点标题")
    evidence: list[str] = Field(default_factory=list, description="证据列表")
    severity: str = Field(..., description="严重程度：高/中/低")


class Suggestion(BaseModel):
    title: str = Field(..., description="建议标题")
    target_user: str = Field(..., description="目标用户")
    business_model: str = Field(..., description="商业模式")
    feasibility: str = Field(..., description="可行性：低/中/高")
    competition: str = Field(..., description="竞争程度：低/中/高")


class AIAnalysis(BaseModel):
    pain_points: list[PainPoint] = Field(default_factory=list, description="痛点列表")
    suggestions: list[Suggestion] = Field(default_factory=list, description="建议列表")


class ResultResponse(BaseModel):
    task_id: str
    created_at: datetime
    keyword: str
    platforms: list[str]
    summary: Summary
    ai_analysis: AIAnalysis

    class Config:
        from_attributes = True


class VisualizationResponse(BaseModel):
    task_id: str
    platform_distribution: dict[str, int] = Field(default_factory=dict, description="各平台数据量分布")
    heat_trend: list[dict[str, Any]] = Field(default_factory=list, description="热度趋势数据")
    pain_point_distribution: dict[str, int] = Field(default_factory=dict, description="痛点类型分布")
