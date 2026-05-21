
from datetime import (
    datetime,
    timezone,
    timedelta,
    date
)
from app.modules.progress_engine.services.engine_logic import (
                                    EngineLogic
                                )
from sqlalchemy.orm import (
    Session,
    joinedload
)

from app.common.enums.topic_status import (
    TopicStatus
)
from app.modules.curriculum.models.curriculum import (
    Topic
)
from app.modules.exams.models.exam_profile import (
    ExamProfile
)
from app.modules.progress_engine.models.progress import (
    TopicProgress
)

from app.modules.recommendation.models.recommendation_snapshot import (
    RecommendationSnapshot
)

from app.modules.recommendation.services.recommendation_engine import (
    RecommendationEngine
)

from app.modules.recommendation.services.gemini_provider import (
    GeminiProvider
)
from app.modules.recommendation.models.daily_task import (
    DailyTask
)
from app.modules.study.models.study_session import (
    StudySession
)

class RecommendationGenerator:

    @staticmethod
    async def generate_daily(
        db: Session,
        force: bool = False
    ):
        topics = (

            db.query(Topic)

            .options(

                joinedload(
                    Topic.subject
                ),

                joinedload(
                    Topic.reviews
                )

            )

            .all()

        )

        recommendations = []
        progresses = []

        exam = (
            db.query(ExamProfile)
            .order_by(
                ExamProfile.exam_date.asc()
            )
            .first()
        )

        temporal_pressure = (
            RecommendationEngine
            .calculate_temporal_pressure(

                exam.exam_date
                if exam else None

            )
        )

        for topic in topics:

            progress = (

                db.query(TopicProgress)

                .filter(
                    TopicProgress.topic_id == topic.id
                )

                .first()

            )

            if not progress:
                

                progress = TopicProgress(

                    topic_id=topic.id,

                    domain_score=0,

                    retention_score=0,

                    strategic_priority=0,

                    mastery_score=0,

                    backlog_score=0,

                    total_questions=0,

                    total_correct=0,

                    study_count=0,

                    status=TopicStatus.NEW

                )
                db.add(progress)
                db.flush()
                

            progress.retention_score = (
                EngineLogic.calculate_retention(

                    progress.last_studied_at,

                    progress.domain_score or 0,

                    progress.total_questions or 0

                )
            )

            score = (
                RecommendationEngine
                .calculate_priority(
                    progress,
                    temporal_pressure
                )
            )

            status = progress.status

            backlog_bonus = (
                (progress.backlog_score or 0) * 0.05
            )

            strategic_new_score = (

                (
                    topic.subject.weight
                    if topic.subject
                    else 1
                ) * 0.4 +

                (
                    topic.weight or 1
                ) * 0.3 +

                (
                    getattr(
                        topic,
                        "frequency_weight",
                        1
                    ) or 1
                ) * 0.2 +

                (
                    getattr(
                        topic,
                        "roi_score",
                        1
                    ) or 1
                ) * 0.1 +

                backlog_bonus

            )

            recommendations.append({

                "topic_id":
                    progress.topic_id,

                "topic_name":
                    topic.name,

                "subject_name":
                    topic.subject.name
                    if topic.subject
                    else "Sem matéria",

                "strategic_priority":

                    (

                        strategic_new_score

                        if status == TopicStatus.NEW

                        else score

                    ),

                "status":
                    status,

                "mastery_score":
                    progress.mastery_score or 0,

                "retention_score":
                    progress.retention_score or 0,

                "backlog_score":
                    progress.backlog_score or 0,

                "total_questions":
                    progress.total_questions or 0,

                "next_review_at":
                    progress.next_review_at,

                "study_count":
                    progress.study_count or 0,   

                "reason":
                    RecommendationEngine
                    .generate_reason(
                        progress
                    ),
                
                "strategic_new_score":
                    strategic_new_score,

            })

            progresses.append(progress)

        
        db.commit()
        # =========================
        # COGNITIVE GROUPS
        # =========================

        now = datetime.now(timezone.utc)

        reviews = [

            r for r in recommendations

            if (

                r.get("next_review_at")

                and

                r["next_review_at"] <= now

            )

        ]
        reviews = sorted(

            reviews,

            key=lambda x:
                x["strategic_priority"],

            reverse=True

        )
        review_ids = {

            r["topic_id"]

            for r in reviews

        }

        learning_topics = [

            r for r in recommendations

            if (

                r["topic_id"] not in review_ids

                and

                (

                    r["status"] == TopicStatus.LEARNING

                    or

                    (
                        (r["mastery_score"] or 0) < 75
                        and
                        (r["total_questions"] or 0) > 0
                    )

                )

            )

        ]

        learning_topics = sorted(

            learning_topics,

            key=lambda x:
                x["strategic_priority"],

            reverse=True

        )

        new_topics = sorted(

            [

                r for r in recommendations

                if r["status"] == TopicStatus.NEW

            ],

            key=lambda x:
                x["strategic_new_score"],

            reverse=True

        )[:15]
          
    
        mastered = [
            r for r in recommendations
            if r["status"] == TopicStatus.MASTERED
        ]

        mastered = sorted(

            mastered,

            key=lambda x:
                x["strategic_priority"],

            reverse=True

        )

        # =========================
        # EXAM METRICS
        # =========================

        exam_metrics = (
            RecommendationEngine
            .calculate_pacing_metrics(
                progresses,
                exam.exam_date if exam else None
            )
        )

        

        velocity_metrics = (
            RecommendationEngine
            .calculate_velocity_metrics(
                progresses,
                exam.exam_date if exam else None
            )
        )
        coverage_metrics = (

            RecommendationEngine
            .calculate_coverage_metrics(
                progresses
            )

        )

        if coverage_metrics["coverage_rate"] < 15:

            focus_limit = 2

        elif coverage_metrics["coverage_rate"] < 30:

            focus_limit = 3

        else:

            focus_limit = max(

                4,

                int(
                    exam_metrics[
                        "required_daily_topics"
                    ] * 2
                )

            )

        focus = learning_topics[:focus_limit]

        minimum_focus = 4

        if coverage_metrics["coverage_rate"] < 20:
            minimum_focus = 2

        elif coverage_metrics["coverage_rate"] < 40:
            minimum_focus = 3

        if len(focus) < minimum_focus:

            remaining_slots = (
                10 - len(focus)
            )

            focus.extend(
                new_topics[:min(
                    remaining_slots,
                    3
                )]
            )

        focus_ids = {

            item["topic_id"]

            for item in focus

        }

        new_topics = [

            r for r in new_topics

            if r["topic_id"] not in focus_ids

        ]

        learning = [

            r for r in learning_topics

            if r["topic_id"] not in focus_ids

        ]
        learning = sorted(

            learning,

            key=lambda x:
                x["strategic_priority"],

            reverse=True

        )

        daily_workload = (
            RecommendationEngine.generate_daily_workload(
                reviews,
                focus,
                learning,
                new_topics,
                exam_metrics,
                velocity_metrics,
                coverage_metrics
            )
        )

        # =========================
        # DEFAULT AI INSIGHT
        # =========================

        if len(reviews) == 0:

            insight = {

                "message":
                    (
                        "Seu plano inicial foi criado "
                        "para ampliar cobertura do edital."
                    ),

                "strategy":
                    (
                        "Priorize constância e avance "
                        "nos tópicos fundamentais."
                    ),

                "motivation":
                    (
                        "A construção da base agora "
                        "define sua velocidade futura."
                    )

            }

        else:

            insight = {

                "message":
                    (
                        "Continue focando nos tópicos "
                        "prioritários."
                    ),

                "strategy":
                    (
                        "Priorize revisões vencidas "
                        "e tópicos com baixa retenção."
                    ),

                "motivation":
                    (
                        "Consistência diária leva "
                        "à aprovação."
                    )

            }

        # =========================
        # AI COACH
        # =========================

        try:

            provider = GeminiProvider()

            generated_insight = await (
                provider.generate_insight({

                    "reviews":
                        reviews,

                    "focus":
                        focus,

                    "learning":
                        learning,

                    "new_topics":
                        new_topics,

                    "exam_metrics":
                        exam_metrics

                }))
            if generated_insight:

                insight = generated_insight

        except Exception as e:

            print(
                "Gemini Error:",
                str(e)
            )

        # =========================
        # RECENT TASKS
        # =========================

        

        today_snapshot = (

            db.query(RecommendationSnapshot)

            .filter(

                RecommendationSnapshot.generated_at >= (
                    datetime.now(timezone.utc)
                    .replace(
                        hour=0,
                        minute=0,
                        second=0,
                        microsecond=0
                    )
                )

            )

           .order_by(
                RecommendationSnapshot.generated_at.desc()
            )

           .first()

        )

        
        
        existing_tasks = (

            db.query(DailyTask)

            .filter(
                DailyTask.task_date == date.today()
            )

            .all()

        )


        study_sessions = (

            db.query(StudySession)

            .filter(
                StudySession.created_at >= (
                    datetime.now(timezone.utc)
                    .replace(
                        hour=0,
                        minute=0,
                        second=0,
                        microsecond=0
                    )
                )
            )

            .all()

        )

        reconciliation = (

            RecommendationEngine
            .reconcile_daily_tasks(

                db,
                existing_tasks,
                study_sessions

            )
        )
        existing_tasks = (

            db.query(DailyTask)

            .filter(
                DailyTask.task_date == date.today()
            )

            .all()

        )

        if existing_tasks and not force:

            pending_tasks = [

                task for task in existing_tasks

                if (
                    not task.auto_completed
                    and
                    not task.completed
                )

            ]

            if len(pending_tasks) == 0:

                return {

                    "daily_completed": True,

                    "message":
                        "Missão diária já concluída.",

                    "tasks": existing_tasks

                }
            if today_snapshot:

                return {

                    "success": True,

                    "message":
                        "Today's plan already exists.",

                    "snapshot_id":
                        today_snapshot.id,

                    "pending_tasks":
                        len(pending_tasks),

                    "reconciliation":
                        reconciliation

                }
        daily_plan = {

            "reviews":
                reviews,

            "focus":
                focus,

            "learning":
                learning,

            "new_topics":
                new_topics,

            "mastered":
                mastered

        }
        # =========================
        # SNAPSHOT
        # =========================

        def serialize_datetime(obj):

            if isinstance(obj, datetime):
                return obj.isoformat()

            if isinstance(obj, list):
                return [
                    serialize_datetime(i)
                    for i in obj
                ]

            if isinstance(obj, dict):
                return {
                    k: serialize_datetime(v)
                    for k, v in obj.items()
                }

            return obj

        snapshot = RecommendationSnapshot(

            focus=serialize_datetime(
                daily_plan
            ),

            secondary=serialize_datetime({

                "daily_workload":
                    daily_workload,

                "coverage_metrics":
                    coverage_metrics,

                "velocity_metrics":
                    velocity_metrics,

                "exam_metrics":
                    exam_metrics,

                "reconciliation":
                    reconciliation

            }),

            ai_insight=serialize_datetime(
                insight
            ),

            recommendation_type="daily_plan",

            completed=False,

        )

        db.add(snapshot)

        db.query(DailyTask).filter(

            DailyTask.is_active == True

        ).update({

            "is_active": False

        })

        db.commit()

        for task in daily_workload["tasks"]:

            db_task = DailyTask(

                snapshot_id=snapshot.id,

                task_type=task["type"],

                priority=task["priority"],

                subject_name=task["subject"],

                topic_name=task["topic"],

                questions=task["questions"],

                reason=task["reason"],
                is_active=True,
                task_date=date.today()

            )

            db.add(db_task)

        db.commit()

        db.refresh(snapshot)

        # =========================
        # RESPONSE
        # =========================

        return {

            "success": True,

            "snapshot_id":
                snapshot.id,

            "data": {

                "daily_plan":
                    daily_plan,

                "exam_metrics":
                    exam_metrics,
                "velocity_metrics":
                    velocity_metrics,
                "daily_workload":
                    daily_workload,
                "reconciliation":
                    reconciliation,
                "coverage_metrics":
    coverage_metrics,

                "ai_insight":
                    insight

            }

        }