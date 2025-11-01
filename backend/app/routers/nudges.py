from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/nudges", tags=["nudges"])

class Nudge(BaseModel):
    title: str
    message: str
    severity: str  # info | warn | urgent

@router.get("")
def list_nudges():
    return [{"title":"Quick catch-up","message":"You’re 25 min shy of median.","severity":"info"}]

class NudgeReq(BaseModel):
    student: str
    module: str
    week: int
    coach_tone: str
    stats: dict

@router.post("/ai-nudge", response_model=Nudge)
def ai_nudge(payload: NudgeReq):
    # TODO: call local LLM (e.g., Ollama) using payload.stats
    return Nudge(title=f"Quick catch-up for {payload.module}",
                 message="You logged 12 min vs ~37. Try a 15-min session today.",
                 severity="info")
