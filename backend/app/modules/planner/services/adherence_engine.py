from datetime import (
    datetime,
    timedelta,
    timezone,
)

from sqlalchemy.orm import Session

from sqlalchemy import func

from app.modules.recommendation.models.daily_task import (
    DailyTask
)


class AdherenceEngine:

    @staticmethod
    def calculate_adherence(
        db: Session,
        days: int = 7,
    ):

        since = (

            datetime.now(
                timezone.utc
            )

            -

            timedelta(days=days)
        )

        total_tasks = (

            db.query(
                func.count(DailyTask.id)
            )

            .filter(
                DailyTask.created_at >= since
            )

            .scalar()
        )

        if total_tasks == 0:
            return 100

        completed_tasks = (

            db.query(
                func.count(DailyTask.id)
            )

            .filter(
                DailyTask.created_at >= since
            )

            .filter(
                DailyTask.completed == True
            )

            .scalar()
        )

        adherence = (
            completed_tasks
            /
            total_tasks
        ) * 100

        return round(
            adherence,
            1
        )