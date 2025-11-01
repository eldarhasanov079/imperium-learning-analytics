from fastapi import APIRouter, Query
from pydantic import BaseModel
from typing import List, Optional

router = APIRouter(prefix="/engagement", tags=["engagement"])

class WeeklyEngagement(BaseModel):
    module_id: str
    week: int
    minutes_video: float
    lms_interactions: int
    cohort_median_minutes: float
    percentile: float

@router.get("/weekly", response_model=List[WeeklyEngagement])
def get_weekly(module_id: Optional[str] = None, week: Optional[int] = None):
    # TODO: replace with real aggregation
    demo = WeeklyEngagement(
        module_id=module_id or "CS101", week=week or 6,
        minutes_video=12.0, lms_interactions=20,
        cohort_median_minutes=40.0, percentile=25.0
    )
    return [demo]
