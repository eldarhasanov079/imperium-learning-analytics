from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/attendance", tags=["attendance"])

class AttendanceIn(BaseModel):
    lecture_id: str
    attended: bool

@router.post("")
def record_attendance(payload: AttendanceIn):
    # Persist to DB; return simple echo
    return {"ok": True, **payload.model_dump()}
