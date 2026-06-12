from sqlalchemy.orm import Session

from app.modules.study.models.study_session import (
    StudySession
)

from app.modules.study.schemas.study_session import (
    StudySessionCreate
)

from app.modules.progress_engine.services.progress_service import (
    ProgressEngineService
)



class StudyService:

    @staticmethod
    def create_session(
        db: Session,
        session_in: StudySessionCreate
    ):

        new_session = StudySession(
            topic_id=session_in.topic_id,
            total_questions=session_in.total_questions,
            correct_answers=session_in.correct_answers,
            study_type=session_in.study_type,
            duration_minutes=session_in.duration_minutes,
            notes=session_in.notes
        )

        db.add(new_session)

        db.commit()

        db.refresh(new_session)

        progress = (
            ProgressEngineService
            .process_study_session(
                db,
                new_session
            )
        )



        return progress