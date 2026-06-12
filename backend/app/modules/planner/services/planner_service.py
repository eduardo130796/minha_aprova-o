from sqlalchemy.orm import Session
from app.modules.recommendation.models.daily_task import (
    DailyTask,
)
from app.modules.exams.models.exam_profile import (
    ExamProfile,
    ExamTopic,
    ExamRole,
)
from app.modules.exams.services.coverage_service import (
    CoverageService,
)

from app.modules.recommendation.models.recommendation_snapshot import (
    RecommendationSnapshot,
)

from app.modules.progress_engine.models.progress import (
    TopicProgress,
)

from app.modules.study.models.study_session import (
    StudySession,
)



from app.modules.gamification.models.gamification import (
    Streak,
)

class PlannerService:

    # =========================================================
    # TODAY MISSION
    # =========================================================

    @staticmethod
    async def get_today_mission(
        db: Session,
    ):

        from app.modules.recommendation.services.adaptive_planning import (
            AdaptivePlanningService
        )
        from sqlalchemy import func
        from datetime import date

        snapshot = (

            db.query(
                RecommendationSnapshot
            )

            .filter(
                func.date(RecommendationSnapshot.generated_at)
                == date.today()
            )

            .order_by(
                RecommendationSnapshot.generated_at.desc()
            )

            .first()
        )

        if not snapshot:

            await AdaptivePlanningService.generate_daily_plan(
                db=db,
                force=False
            )

            # Re-fetch the newly created snapshot
            snapshot = (
                db.query(RecommendationSnapshot)
                .filter(
                    func.date(RecommendationSnapshot.generated_at)
                    == date.today()
                )
                .order_by(RecommendationSnapshot.generated_at.desc())
                .first()
            )

            if not snapshot:
                return None

        tasks = (

            db.query(
                DailyTask
            )

            .filter(
                DailyTask.snapshot_id
                == snapshot.id,
                DailyTask.is_bonus == False,
            )

            .all()
        )

        # =========================================================
        # BONUS MISSION UNLOCK LOGIC
        # =========================================================

        main_tasks = tasks
        bonus_unlocked = bool(main_tasks) and all(
            t.completed for t in main_tasks
        )

        bonus_tasks = []
        if bonus_unlocked:
            # Check if bonus already generated today
            existing_bonus = (
                db.query(DailyTask)
                .filter(
                    DailyTask.snapshot_id == snapshot.id,
                    DailyTask.is_bonus == True,
                )
                .all()
            )
            if existing_bonus:
                bonus_tasks = existing_bonus
            else:
                bonus_tasks = await AdaptivePlanningService.generate_bonus_tasks(
                    db=db,
                    snapshot=snapshot,
                )

        progresses = (
            db.query(
                TopicProgress
            ).all()
        )

        total_retention = 0
        total_mastery = 0
        total_backlog = 0

        if progresses:

            total_retention = sum([
                p.retention_score or 0
                for p in progresses
            ]) / len(progresses)

            total_mastery = sum([
                p.mastery_score or 0
                for p in progresses
            ]) / len(progresses)

            total_backlog = sum([
                p.backlog_score or 0
                for p in progresses
            ]) / len(progresses)


        coverage = 0

        active_exam = (
            db.query(ExamProfile)
            .first()
        )

        if active_exam:

            coverage_data = (
                CoverageService.calculate_exam_coverage(
                    db=db,
                    exam_id=active_exam.id,
                )
            )

            coverage = coverage_data.get(
                "total_coverage_pct",
                0
            )

        briefing = (
            snapshot.ai_insight
            or {}
        )

        strategist = briefing.get(
            "strategist_briefing",
            {}
        )

        return {

            "mission": {

                "planning_mode":
                    snapshot.recommendation_type,

                "headline":
                    strategist.get(
                        "headline",
                        "Missão diária preparada."
                    ),

                "focus":
                    strategist.get(
                        "focus",
                        "Continuar evolução."
                    ),

                "motivation":
                    briefing.get(
                        "motivation",
                        ""
                    ),
            },

            "metrics": {

                "coverage":
                    round(
                        coverage,
                        1,
                    ),

                "retention":
                    round(
                        total_retention,
                        1,
                    ),

                "mastery":
                    round(
                        total_mastery,
                        1,
                    ),

                "backlog":
                    round(
                        total_backlog,
                        1,
                    ),
            },

            "tasks": [

                {

                    "id":
                        task.id,
                    "topic_id": task.topic_id,

                    "task_type":
                        task.task_type,

                    "priority":
                        task.priority,
                    

                    "subject_name":
                        task.subject_name,

                    "topic_name":
                        task.topic_name,

                    "questions":
                        task.questions,

                    "recommended_mode":
                        task.recommended_mode,

                    "estimated_effort":
                        task.estimated_effort,

                    "cognitive_load":
                        task.cognitive_load,

                    "reason":
                        task.reason,

                    "completed":
                        task.completed,

                    "is_bonus":
                        getattr(task, "is_bonus", False),
                }

                for task in main_tasks
            ],

            "bonus_unlocked": bonus_unlocked,

            "bonus_tasks": [
                {
                    "id": bt.id,
                    "topic_id": bt.topic_id,
                    "task_type": bt.task_type,
                    "priority": bt.priority,
                    "subject_name": bt.subject_name,
                    "topic_name": bt.topic_name,
                    "questions": bt.questions,
                    "recommended_mode": bt.recommended_mode,
                    "estimated_effort": getattr(bt, "estimated_effort", 30),
                    "cognitive_load": getattr(bt, "cognitive_load", "medium"),
                    "reason": getattr(bt, "reason", None),
                    "completed": bt.completed,
                    "is_bonus": True,
                }
                for bt in bonus_tasks
            ],

            "insights": [

                briefing.get(
                    "strategy",
                    ""
                )
            ],

            "warnings": [],

            "generated_at":
                snapshot.generated_at.isoformat(),
        }

    # =========================================================
    # DASHBOARD
    # =========================================================

    @staticmethod
    def get_dashboard_overview(
        db: Session,
    ):

        progresses = (
            db.query(
                TopicProgress
            ).all()
        )

        mastered_topics = len([
            p for p in progresses
            if p.status == "MASTERED"
        ])

        overdue_reviews = len([
            p for p in progresses
            if p.status == "OVERDUE"
        ])

        total_retention = 0
        total_mastery = 0

        if progresses:

            total_retention = sum(
                p.retention_score or 0
                for p in progresses
            ) / len(progresses)

            total_mastery = sum(
                p.mastery_score or 0
                for p in progresses
            ) / len(progresses)

        sessions = (
            db.query(
                StudySession
            ).all()
        )

        total_questions = sum(
            s.total_questions or 0
            for s in sessions
        )

        total_correct = sum(
            s.correct_answers or 0
            for s in sessions
        )

        accuracy = 0

        if total_questions > 0:

            accuracy = (
                total_correct
                / total_questions
            ) * 100

        coverage_data = {
            "total_coverage_pct": 0,
            "readiness_score": 0,
            "risk_level": "unknown",
            "blind_spots_count": 0,
        }

        total_topics = 0

        active_exam = (
            db.query(
                ExamProfile
            )
            .first()
        )

        if active_exam:

            coverage_data = (
                CoverageService.calculate_exam_coverage(
                    db=db,
                    exam_id=active_exam.id,
                )
            )

            total_topics = (

                db.query(
                    ExamTopic
                )

                .join(
                    ExamRole,
                    ExamTopic.role_id
                    == ExamRole.id
                )

                .filter(
                    ExamRole.exam_id
                    == active_exam.id
                )

                .count()
            )

        streak_data = (
            db.query(
                Streak
            )
            .first()
        )

        study_streak = (
            streak_data.current_streak
            if streak_data
            else 0
        )

        return {

            "total_topics":
                total_topics,

            "mastered_topics":
                mastered_topics,

            "overdue_reviews":
                overdue_reviews,

            "overall_retention":
                round(
                    total_retention,
                    1,
                ),

            "overall_mastery":
                round(
                    total_mastery,
                    1,
                ),

            "total_questions":
                total_questions,

            "accuracy":
                round(
                    accuracy,
                    1,
                ),

            "study_streak":
                study_streak,

            "coverage_percentage":
                coverage_data.get(
                    "total_coverage_pct",
                    0,
                ),

            "readiness_score":
                coverage_data.get(
                    "readiness_score",
                    0,
                ),

            "risk_level":
                coverage_data.get(
                    "risk_level",
                    "unknown",
                ),

            "blind_spots_count":
                coverage_data.get(
                    "blind_spots_count",
                    0,
                ),
        }