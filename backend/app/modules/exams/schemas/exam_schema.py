from pydantic import BaseModel
from typing import Optional


class ExamUploadResponse(BaseModel):

    success: bool

    exam_id: int

    exam_name: str

    subjects_count: int

    tokens: int

    latency_ms: int

    message: Optional[str] = None