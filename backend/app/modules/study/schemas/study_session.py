from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class StudySessionCreate(BaseModel):
    topic_id: int
    total_questions: int
    correct_answers: int

    study_type: str
    duration_minutes: Optional[int] = None
    notes: Optional[str] = None

class StudySessionResponse(BaseModel):
    id: int
    topic_id: int
    total_questions: int
    correct_answers: int
    created_at: datetime
    study_type: str
    duration_minutes: Optional[int]
    notes: Optional[str]

    class Config:
        from_attributes = True
