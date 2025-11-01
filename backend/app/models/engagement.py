"""Engagement data models."""

from datetime import date
from typing import Optional

from pydantic import BaseModel, Field


class EngagementMetrics(BaseModel):
    """Individual engagement metrics."""
    
    student_id: str
    date: date
    login_count: int = Field(ge=0)
    time_spent_minutes: float = Field(ge=0)
    page_views: int = Field(ge=0)
    assignments_submitted: int = Field(ge=0)


class WeeklyEngagement(BaseModel):
    """Weekly aggregated engagement data."""
    
    student_id: str
    week_start: date
    week_end: date
    total_logins: int = Field(ge=0)
    total_time_minutes: float = Field(ge=0)
    total_page_views: int = Field(ge=0)
    assignments_completed: int = Field(ge=0)
    engagement_score: Optional[float] = Field(None, ge=0, le=100)

