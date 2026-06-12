from datetime import (
    datetime,
    timezone,
)

from sqlalchemy.orm import Session

from app.modules.recommendation.models.daily_task import (
    DailyTask
)

from app.modules.progress_engine.models.progress import (
    Review,
    ReviewStatus,
)
from app.modules.study.models.study_session import (
    StudySession
)

from app.modules.progress_engine.models.progress import (
    TopicProgress,
)

from app.modules.progress_engine.services.progress_service import (
    ProgressEngineService
)

from app.modules.review.services.review_engine import (
    ReviewEngine
)


from datetime import (
    datetime,
    timezone,
)

from sqlalchemy.orm import Session

from app.modules.recommendation.models.daily_task import (
    DailyTask
)

from app.modules.progress_engine.models.progress import (
    Review,
    ReviewStatus,
)
from app.modules.study.models.study_session import (
    StudySession
)

from app.modules.progress_engine.models.progress import (
    TopicProgress,
)

from app.modules.progress_engine.services.progress_service import (
    ProgressEngineService
)

from app.modules.review.services.review_engine import (
    ReviewEngine
)
from app.modules.recommendation.models.recommendation_snapshot import (
    RecommendationSnapshot
)


class TaskCompletionService:

    @staticmethod
    def complete_task(
        db: Session,
        task_id: int,
    ):

        task = (
            db.query(DailyTask)
            .filter(
                DailyTask.id == task_id
            )
            .first()
        )

        if not task:
            raise Exception(
                "Task não encontrada."
            )

        if task.completed:
            return {
                "success": True,
                "task_id": task.id,
                "completed": True
            }

        task.completed = True

        task.completion_date = datetime.now(
            timezone.utc
        )

        db.flush()

        # =====================================================
        # VERIFICA CONCLUSÃO DA MISSÃO PRINCIPAL
        # =====================================================

        if not getattr(task, "is_bonus", False):

            main_tasks = (

                db.query(DailyTask)

                .filter(
                    DailyTask.snapshot_id == task.snapshot_id,
                    DailyTask.is_bonus == False
                )

                .all()
            )

            mission_completed = (

                len(main_tasks) > 0
                and
                all(
                    t.completed
                    for t in main_tasks
                )
            )

            if mission_completed:

                snapshot = (

                    db.query(
                        RecommendationSnapshot
                    )

                    .filter(
                        RecommendationSnapshot.id
                        == task.snapshot_id
                    )

                    .first()
                )

                if snapshot:

                    snapshot.mission_completed = True
                    snapshot.completed = True

                    db.add(snapshot)

        db.commit()

        db.refresh(task)

        return {

            "success": True,

            "task_id": task.id,

            "completed": True,

            "completion_date": (

                task.completion_date.isoformat()

                if task.completion_date

                else None
            )
        }