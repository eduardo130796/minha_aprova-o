from datetime import date, timedelta
from typing import Dict

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.modules.recommendation.models.daily_task import (
    DailyTask,
)


class EvaluationService:

    # =========================================================
    # ADHERENCE
    # =========================================================

    @staticmethod
    def calculate_adherence(
        db: Session,
        days: int = 7,
    ) -> Dict:
        """
        Calculates execution adherence for the recent period.

        Measures:
        - total tasks
        - completed tasks
        - skipped tasks
        - adherence percentage
        """

        start_date = (
            date.today() - timedelta(days=days)
        )

        base_query = (
            db.query(DailyTask)
            .filter(
                DailyTask.task_date >= start_date
            )
        )

        total_tasks = base_query.count()

        completed_tasks = (
            base_query.filter(
                DailyTask.completed.is_(True)
            )
            .count()
        )

        skipped_tasks = (
            base_query.filter(
                DailyTask.is_skipped.is_(True)
            )
            .count()
        )

        adherence_pct = 50.0

        if total_tasks <= 0:

            return {

                "adherence_pct": 50.0,

                "total_count": 0,

                "completed_count": 0,

                "skipped_count": 0,
            }
        raw_score = (

            (

                completed_tasks

                -

                (skipped_tasks * 0.5)

            )

            /

            total_tasks

            * 100
        )

        adherence_pct = round(

            max(0, raw_score),

            1,
        )

        return {
            "adherence_pct": adherence_pct,

            "total_count": total_tasks,

            "completed_count": completed_tasks,

            "skipped_count": skipped_tasks,
        }

    # =========================================================
    # VELOCITY VALIDATION
    # =========================================================

    @staticmethod
    def validate_velocity(
        db: Session,
        days: int = 7,
    ) -> float:
        """
        Compares actual study duration
        against planned effort.

        Returns:
        - >1.0 → student takes longer
        - <1.0 → student is faster
        """

        start_date = (
            date.today() - timedelta(days=days)
        )

        tasks = (
            db.query(DailyTask)
            .filter(
                DailyTask.task_date >= start_date,

                DailyTask.completed.is_(True),

                DailyTask.actual_duration.isnot(None),

                DailyTask.estimated_effort.isnot(None),

                DailyTask.actual_duration > 0,

                DailyTask.estimated_effort > 0,
            )
            .all()
        )

        if not tasks:
            return 1.0

        total_actual = sum(
            t.actual_duration or 0
            for t in tasks
        )

        total_estimated = sum(
            t.estimated_effort or 0
            for t in tasks
        )

        if total_estimated <= 0:
            return 1.0

        velocity_ratio = (
            total_actual / total_estimated
        )

        return round(
            max(0.3, min(velocity_ratio, 3.0)),
            2,
        )

    # =========================================================
    # PEDAGOGICAL GAIN
    # =========================================================

    @staticmethod
    def get_pedagogical_gain(
        db: Session,
        days: int = 7,
    ) -> float:
        """
        Estimates recent pedagogical gain
        based on completion quality.

        Current MVP metric:
        average completion quality.
        """

        start_date = (
            date.today() - timedelta(days=days)
        )

        avg_quality = (
            db.query(
                func.avg(
                    DailyTask.completion_quality
                )
            )
            .filter(
                DailyTask.task_date >= start_date,

                DailyTask.completed.is_(True),

                DailyTask.completion_quality.isnot(None),
            )
            .scalar()
        )

        if avg_quality is None:
            return 0.0

        return round(
            float(avg_quality),
            1,
        )