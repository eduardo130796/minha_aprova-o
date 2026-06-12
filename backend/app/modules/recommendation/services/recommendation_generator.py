from datetime import (
    datetime,
    timezone,
    date,
)

from sqlalchemy.orm import (
    Session,
)

from app.modules.recommendation.models.daily_task import (
    DailyTask,
)

from app.modules.recommendation.models.recommendation_snapshot import (
    RecommendationSnapshot,
)

from app.modules.recommendation.services.recommendation_engine import (
    RecommendationEngine,
)

from app.modules.study.models.study_session import (
    StudySession,
)


class RecommendationGenerator:

    # =========================================================
    # DATETIME HELPERS
    # =========================================================

    @staticmethod
    def utc_now():
        return datetime.now(timezone.utc)

    @staticmethod
    def utc_today():
        return RecommendationEngine.utc_today()

    @staticmethod
    def utc_day_start():
        return (
            RecommendationGenerator
            .utc_now()
            .replace(
                hour=0,
                minute=0,
                second=0,
                microsecond=0,
            )
        )

    # =========================================================
    # MAIN ENTRYPOINT
    # =========================================================

    @staticmethod
    async def generate_daily(
        db: Session,
        force: bool = False,
        user_id: int = 1,
    ):

        # =====================================================
        # STEP 1 — LOAD TODAY TASKS
        # =====================================================

        existing_tasks = (
            db.query(DailyTask)
            .filter(
                DailyTask.task_date
                ==
                RecommendationGenerator.utc_today(),

                DailyTask.is_active.is_(True),
            )
            .all()
        )

        # =====================================================
        # STEP 2 — LOAD TODAY STUDY SESSIONS
        # =====================================================

        study_sessions = (
            db.query(StudySession)
            .filter(
                StudySession.created_at
                >=
                RecommendationGenerator.utc_day_start()
            )
            .all()
        )

        # =====================================================
        # STEP 3 — TASK RECONCILIATION
        # =====================================================

        reconciliation = (
            RecommendationEngine
            .reconcile_daily_tasks(
                db,
                existing_tasks,
                study_sessions,
            )
        )

        # =====================================================
        # STEP 4 — CHECK IF MISSION ALREADY EXISTS
        # =====================================================

        if existing_tasks and not force:

            pending_tasks = [

                task

                for task in existing_tasks

                if (
                    not task.completed
                    and
                    not task.auto_completed
                    and
                    not task.is_skipped
                )
            ]

            # -------------------------------------------------
            # MISSION FINISHED
            # -------------------------------------------------

            if not pending_tasks:

                return {

                    "success": True,

                    "daily_completed": True,

                    "message":
                        "Missão diária já concluída.",

                    "tasks":
                        existing_tasks,

                    "reconciliation":
                        reconciliation,
                }

            # -------------------------------------------------
            # EXISTING SNAPSHOT
            # -------------------------------------------------

            today_snapshot = (
                db.query(
                    RecommendationSnapshot
                )
                .filter(
                    RecommendationSnapshot.generated_at
                    >=
                    RecommendationGenerator
                    .utc_day_start()
                )
                .order_by(
                    RecommendationSnapshot
                    .generated_at
                    .desc()
                )
                .first()
            )

            if today_snapshot:

                return {

                    "success": True,

                    "message":
                        "Plano diário já ativo.",

                    "snapshot_id":
                        today_snapshot.id,

                    "tasks":
                        existing_tasks,

                    "reconciliation":
                        reconciliation,
                }

        # =====================================================
        # STEP 5 — GENERATE NEW PLAN
        # =====================================================

        try:

            from app.modules.recommendation.services.adaptive_planning import (
                AdaptivePlanningService
            )

            response = await (
                AdaptivePlanningService
                .generate_daily_plan(
                    db=db,
                    force=force,
                    user_id=user_id,
                )
            )

            # -------------------------------------------------
            # SAFE RESPONSE
            # -------------------------------------------------

            if not response:

                return {

                    "success": False,

                    "message":
                        "Falha ao gerar missão diária.",
                }

            return response

        # =====================================================
        # FAILSAFE
        # =====================================================

        except Exception as e:

            print(
                "[RecommendationGenerator] "
                f"Generation error: {str(e)}"
            )

            return {

                "success": False,

                "message":
                    "Erro interno ao gerar missão.",

                "error":
                    str(e),
            }