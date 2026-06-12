from datetime import date

from sqlalchemy.orm import Session

from app.modules.recommendation.models.daily_task import (
    DailyTask
)


class CarryoverEngine:

    @staticmethod
    def get_pending_tasks(
        db: Session,
    ):

        tasks = (

            db.query(DailyTask)

            .filter(
                DailyTask.completed == False
            )

            # ==================================================
            # BÔNUS NÃO GERA DÍVIDA PEDAGÓGICA
            # ==================================================

            .filter(
                DailyTask.is_bonus == False
            )

            .filter(
                DailyTask.task_date < date.today()
            )

            .all()

        )

        return tasks