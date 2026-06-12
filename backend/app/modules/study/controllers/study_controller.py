from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db

from app.modules.study.schemas.study_session import (
    StudySessionCreate
)

from app.modules.study.services.study_service import (
    StudyService
)

from app.modules.progress_engine.services.engine_logic import EngineLogic

router = APIRouter(
    prefix="/study",
    tags=["Study"]
)


@router.post("/sessions")
async def create_study_session(
    session_in: StudySessionCreate,
    db: Session = Depends(get_db)
):

    progress = StudyService.create_session(
        db,
        session_in
    )

    return {

        "topic_id":
            progress.topic_id,

        "domain_score":
            progress.domain_score,

        "retention_score":
            progress.retention_score,

        "mastery_score":
            progress.mastery_score,

        "strategic_priority":
            progress.strategic_priority,

        "status":
            EngineLogic.translate_status(progress.status),

        "total_questions":
            progress.total_questions,

        "total_correct":
            progress.total_correct,

    }