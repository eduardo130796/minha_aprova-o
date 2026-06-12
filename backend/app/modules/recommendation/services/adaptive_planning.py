from datetime import datetime, timezone, date

from sqlalchemy.orm import Session

from app.modules.progress_engine.models.progress import TopicProgress
from app.modules.recommendation.models.daily_task import DailyTask
from app.modules.recommendation.models.recommendation_snapshot import (
    RecommendationSnapshot,
)
from app.modules.recommendation.services.recommendation_engine import (
            RecommendationEngineV2,
        )
from app.modules.recommendation.services.coach_engine import (
    CoachEngine
)
from app.modules.planner.services.carryover_engine import (
    CarryoverEngine
)
from app.modules.recommendation.services.gemini_provider import (
    GeminiProvider,
)

from app.modules.recommendation.services.snapshot_builder import (
    SnapshotBuilder,
)
from app.modules.recommendation.services.telemetry_service import (
    TelemetryService,
)
from app.modules.recommendation.services.learning_profile_service import (
    LearningProfileService,
)

from app.modules.exams.models.exam_profile import ExamProfile
from app.modules.exams.services.coverage_service import (
    CoverageService,
)
from app.modules.planner.services.mission_engine import (
    MissionEngine
)

from app.modules.recommendation.services.evaluation_service import (
    EvaluationService,
)

from app.modules.recommendation.services.decision_service import (
    DecisionService,
)

from sqlalchemy import func

from typing import List

from app.modules.progress_engine.services.progress_service import ProgressEngineService

from app.modules.study.models.study_session import (
    StudySession,
)

from app.modules.recommendation.enums.planning_mode import (
    PlanningMode,
)
from app.modules.review.services.review_engine import (
    ReviewEngine
)
from app.modules.progress_engine.models.progress import (
    Review,
    ReviewStatus,
)



class AdaptivePlanningService:
    

    @staticmethod
    def detect_planning_mode(
        db: Session,
    ) -> PlanningMode:

        total_sessions = (
            db.query(func.count(StudySession.id))
            .scalar()
            or 0
        )


        try:
            evaluation = (
                EvaluationService.calculate_adherence(
                    db,
                    days=7,
                )
            )

            adherence = (
                evaluation.get(
                    "adherence_pct",
                    50,
                )
                or 100
            )

        except Exception:
            adherence = 50

        exam = (
            db.query(ExamProfile)
            .order_by(ExamProfile.exam_date.asc())
            .first()
        )

        readiness = 0
        days_to_exam = 999

        if exam:

            try:

                coverage = (
                    CoverageService.calculate_exam_coverage(
                        db,
                        exam.id,
                    )
                )

                readiness = (
                    coverage.get(
                        "readiness_score",
                        0,
                    )
                    or 0
                )

            except Exception:
                pass

            if exam.exam_date:

                days_to_exam = (
                    exam.exam_date - date.today()
                ).days

        # =====================================================
        # BOOTSTRAP
        # =====================================================

        if total_sessions < 5:
            return PlanningMode.BOOTSTRAP

        # =====================================================
        # RECOVERY
        # =====================================================

        if adherence < 45:
            return PlanningMode.RECOVERY

        # =====================================================
        # SURVIVAL
        # =====================================================

        if (
            days_to_exam <= 45
            and readiness < 40
        ):
            return PlanningMode.SURVIVAL

        # =====================================================
        # CALIBRATION
        # =====================================================

        if total_sessions < 25:
            return PlanningMode.CALIBRATION

        # =====================================================
        # ADAPTIVE
        # =====================================================

        return PlanningMode.ADAPTIVE
    ENABLE_AI_COACH = False
    @staticmethod
    async def generate_bonus_tasks(
        db: Session,
        snapshot: RecommendationSnapshot,
    ) -> List[DailyTask]:
        """
        Gera tarefas bônus se a missão principal for concluída.
        """
        from app.modules.recommendation.services.recommendation_engine import RecommendationEngineV2
        from app.modules.exams.models.exam_profile import ExamProfile
        from app.modules.recommendation.models.daily_task import DailyTask

        # Get existing main tasks topic_ids
        main_task_topic_ids = {t.topic_id for t in snapshot.tasks if not t.is_bonus}
        main_mission_size = len(main_task_topic_ids)
        bonus_limit = min(
            5,
            max(
                2,
                main_mission_size
            )
        )

        # Derive role_id from DB (same logic as adaptive planning)
        from app.modules.exams.models.exam_profile import ExamRole as ExamRoleModel
        exam_role = (
            RecommendationEngineV2
            .get_active_role(db)
        )
        if not exam_role:
            return []

        # Generate candidates excluding main mission topics
        candidates = RecommendationEngineV2.generate_candidate_tasks(
            db=db,
            role_id=exam_role.id,
            limit=20,  # Fetch more to have room to filter
        )

        # Filter for bonus criteria:
        # NO carryover, NO overdue (those are in main or already excluded)
        # NO tasks already in main mission
        bonus_candidates = [
            c for c in candidates 
            if c["topic_id"] not in main_task_topic_ids
            and c.get("pedagogical_group") == "EXPANSION" # Only expansion for bonus as requested
        ]

        if not bonus_candidates:
            # Fallback to high priority if no expansion
            bonus_candidates = [
                c for c in candidates 
                if c["topic_id"] not in main_task_topic_ids
            ]

        # Take the top ones up to limit
        selected_candidates = bonus_candidates[:bonus_limit]
        
        bonus_tasks = []
        for c in selected_candidates:
            task = DailyTask(
                snapshot_id=snapshot.id,
                topic_id=c["topic_id"],
                task_type=c["task_type"],
                priority="medium", # Bonus is always medium
                subject_name=c["subject_name"],
                topic_name=c["topic_name"],
                questions=c.get("questions", 0),
                recommended_mode=c.get("recommended_mode", "study"),
                task_date=date.today(),
                is_active=True,
                is_bonus=True # Marking as bonus
            )
            db.add(task)
            bonus_tasks.append(task)
        
        if bonus_tasks:
            db.commit()
            
        return bonus_tasks
    @staticmethod
    async def generate_daily_plan(
        db: Session,
        force: bool = False,
    ):
        
        # =====================================================
        # DAILY MISSION CACHE
        # =====================================================

        if not force:

            existing_snapshot = (

                db.query(
                    RecommendationSnapshot
                )

                .filter(
                    func.date(
                        RecommendationSnapshot.generated_at
                    )
                    == date.today()
                )

                .order_by(
                    RecommendationSnapshot.generated_at.desc()
                )

                .first()
            )

            if existing_snapshot:

                existing_tasks = (

                    db.query(DailyTask)

                    .filter(
                        DailyTask.snapshot_id
                        == existing_snapshot.id
                    )

                    .all()
                )

                return {

                    "success": True,

                    "cached": True,

                    "snapshot_id":
                        existing_snapshot.id,

                    "tasks_count":
                        len(existing_tasks),

                    "mission":
                        {
                            "tasks":
                                existing_snapshot.focus
                        },

                    "message":
                        "Missão diária já gerada."
                }

        # =====================================================
        # 0. REFRESH PROFILE
        # =====================================================

        try:

            LearningProfileService.refresh_user_profile(
                db,
            )

        except Exception as e:

            print(
                f"[AdaptivePlanning] "
                f"Profile refresh failed: {str(e)}"
            )

        # =====================================================
        # 1. DETECT MODE
        # =====================================================

        planning_mode = (
            AdaptivePlanningService
            .detect_planning_mode(
                db,
            )
        )

        # =====================================================
        # 2. ACTIVE ROLE
        # =====================================================

        

        role = (
            RecommendationEngineV2
            .get_active_role(db)
        )

        strategy = (
            RecommendationEngineV2
            .get_planning_strategy(
                role
            )
        )
        adherence_data = (

            EvaluationService
            .calculate_adherence(
                db=db,
                days=7,
            )
        )

        adherence = (
            adherence_data[
                "adherence_pct"
            ]
        )
        # =====================================================
        # ADAPTIVE LOAD
        # =====================================================

        if adherence < 40:

            strategy[
                "subjects_per_day"
            ] = max(

                2,

                strategy[
                    "subjects_per_day"
                ] - 2
            )

            strategy[
                "questions_per_task"
            ] = max(

                10,

                strategy[
                    "questions_per_task"
                ] - 10
            )

        elif adherence < 70:

            strategy[
                "subjects_per_day"
            ] = max(

                2,

                strategy[
                    "subjects_per_day"
                ] - 1
            )

            strategy[
                "questions_per_task"
            ] = max(

                10,

                strategy[
                    "questions_per_task"
                ] - 5
            )

        elif adherence >= 90:

            strategy[
                "questions_per_task"
            ] += 5

        if not role:

            raise Exception(
                "Nenhum cargo ativo encontrado."
            )

        # =====================================================
        # 3. BUILD SNAPSHOT
        # =====================================================

        snapshot_data = (
            SnapshotBuilder
            .build_snapshot_by_mode(
                db=db,
                planning_mode=planning_mode,
            )
        )

        if not snapshot_data:

            raise Exception(
                "Falha ao construir snapshot."
            )

        # =====================================================
        # 4. GENERATE CANDIDATE TASKS
        # =====================================================

        candidate_tasks = (
            RecommendationEngineV2
            .generate_candidate_tasks(
                db=db,
                role_id=role.id,
                limit=(
                    strategy["subjects_per_day"]
                    * 8
                ),
            )
        )
        review_tasks = (
            ReviewEngine
            .build_pending_review_tasks(
                db=db
            )
        )

        for rt in review_tasks:
            rt["pedagogical_group"] = "REVIEW"

        candidate_tasks.extend(
            review_tasks
        )
        carryover_tasks = (
            CarryoverEngine
            .get_pending_tasks(
                db
            )
        )

        CARRYOVER_BONUS = 15

        for old_task in carryover_tasks:

            progress = (
                db.query(TopicProgress)
                .filter(
                    TopicProgress.topic_id == old_task.topic_id
                )
                .first()
            )

            base_priority = (
                progress.strategic_priority
                if progress
                else 50
            )

            priority_score = min(
                base_priority + CARRYOVER_BONUS,
                100
            )

            candidate_tasks.append({

                "task_type": old_task.task_type,

                "priority": "high",

                "priority_score": priority_score,

                "pedagogical_group": "CARRYOVER",

                "subject_name":
                    old_task.subject_name,

                "topic_name":
                    old_task.topic_name,

                "topic_id":
                    old_task.topic_id,

                "questions":
                    old_task.questions,

                "recommended_mode":
                    old_task.recommended_mode,

                "estimated_effort":
                    old_task.estimated_effort,

                "cognitive_load":
                    old_task.cognitive_load,

                "reason":
                    "Tarefa pendente "
                    "reagendada automaticamente.",

                "strategic_reasons": [

                    "Backlog acumulado",

                    "Continuidade necessária",

                    "Recuperação de consistência",
                ]
            })

        print("=" * 50)
        print("ROLE:", role.id if role else None)
        print("CANDIDATE_TASKS:", len(candidate_tasks))
        print("REVIEW_TASKS:", len(review_tasks))
        print("CARRYOVER_TASKS:", len(carryover_tasks))
        print("=" * 50)
        if not candidate_tasks:

            raise Exception(
                "Nenhuma tarefa candidata encontrada."
            )

        # =====================================================
        # 5. BUILD AI CONTEXT
        # =====================================================
        candidate_tasks = sorted(

            candidate_tasks,

            key=lambda x: (
                x.get(
                    "priority_score",
                    0
                )
            ),

            reverse=True,
        )

        ai_context = (
            RecommendationEngineV2
            .build_ai_context(
                db=db,
                role_id=role.id,
                candidate_tasks=candidate_tasks,
            )
        )

        snapshot_data["candidate_tasks"] = (
            candidate_tasks
        )

        snapshot_data["ai_context"] = (
            ai_context
        )

        # =====================================================
        # 6. AI STRATEGIC REFINEMENT
        # =====================================================

        usage = {}
        latency = 0
        ai_result = {}

        if AdaptivePlanningService.ENABLE_AI_COACH:

            provider = GeminiProvider()

            try:

                (
                    ai_result,
                    usage,
                    latency,
                ) = await provider.generate_plan_by_mode(
                    planning_mode=planning_mode,
                    snapshot=snapshot_data,
                )

            except Exception as e:

                print(
                    f"[AdaptivePlanning] "
                    f"AI refinement failed: {str(e)}"
                )

        # =====================================================
        # 7. FALLBACK
        # =====================================================

        if not isinstance(ai_result, dict):

            ai_result = {}

        ai_tasks = (
            ai_result.get(
                "tasks",
                [],
            )
            or []
        )

        if not ai_tasks:

            ai_tasks = candidate_tasks[:12]

        # =====================================================
        # 8. HYBRID VALIDATION
        # =====================================================

        validated_tasks = []

        

        valid_topic_ids = {

            t["topic_id"]

            for t in candidate_tasks

            if t.get("topic_id")
        }

        for task in ai_tasks:

            if not isinstance(task, dict):
                continue

            if (
                task.get("topic_id")
                not in valid_topic_ids
            ):

                continue

            validated_tasks.append(task)

        if not validated_tasks:

            validated_tasks = (

                candidate_tasks[
                    : max(
                        10,
                        strategy[
                            "subjects_per_day"
                        ] * 3
                    )
                ]
            )

        unique_topics = set()

        filtered_tasks = []

        for task in validated_tasks:

            topic_id = task.get(
                "topic_id"
            )

            if not topic_id:

                continue

            if topic_id in unique_topics:

                continue

            unique_topics.add(
                topic_id
            )

            filtered_tasks.append(
                task
            )

        validated_tasks = filtered_tasks
        
        balance_result = (
            RecommendationEngineV2
            .balance_candidate_tasks(
                validated_tasks,
                strategy=strategy,
                db=db,
                limit=max(
                    10,
                    strategy[
                        "subjects_per_day"
                    ] * 3
                )
            )
        )
        
        validated_tasks = balance_result["tasks"]
        # Intentionally removed previous mission_composition calculation here

        mission = (

            MissionEngine
            .build_daily_mission(
                tasks=validated_tasks,
                strategy=strategy,
            )
        )
        
        validated_tasks = (
            mission["tasks"]
        )

        # =====================================================
        # 8.5 RECALCULATE FINAL COMPOSITION (SNAPSHOT CONSISTENCY)
        # =====================================================
        mission_composition = {
            "reviews": 0,
            "carryover": 0,
            "new_topics": 0,
            "practice": 0
        }

        for t in validated_tasks:
            group = t.get("pedagogical_group")
            if group == "REVIEW": 
                mission_composition["reviews"] += 1
            elif group == "CARRYOVER": 
                mission_composition["carryover"] += 1
            elif group == "EXPANSION": 
                mission_composition["new_topics"] += 1
            elif group == "PRACTICE": 
                mission_composition["practice"] += 1
        
        # =====================================================
        # 9. STRATEGIC BRIEFING
        # =====================================================

        exam = (
            db.query(ExamProfile)
            .order_by(
                ExamProfile.exam_date.asc()
            )
            .first()
        )

        coverage_data = {}

        if exam:

            try:

                coverage_data = (
                    CoverageService
                    .calculate_exam_coverage(
                        db,
                        exam.id,
                    )
                )

            except Exception as e:

                print(
                    f"[AdaptivePlanning] "
                    f"Coverage error: {str(e)}"
                )

        try:

            evaluation_data = (
                EvaluationService
                .calculate_adherence(
                    db,
                    days=7,
                )
            )

        except Exception:

            evaluation_data = {}

        try:

            briefing = (
                DecisionService
                .format_strategic_explanation(
                    coverage_data,
                    evaluation_data,
                )
            )

        except Exception:

            briefing = {

                "headline":
                    "Missão preparada.",

                "focus":
                    "Continuar avanço sustentável.",
            }

        # =====================================================
        # 10. SNAPSHOT ENTRY
        # =====================================================

        ai_insight = (
            ai_result.get(
                "ai_insight",
                {},
            )
            or {}
        )

        if not isinstance(
            ai_insight,
            dict,
        ):

            ai_insight = {}

        ai_insight[
            "strategist_briefing"
        ] = briefing

        ai_insight[
            "mission_composition"
        ] = mission_composition

        snapshot_entry = (
            RecommendationSnapshot(

                focus=validated_tasks,

                ai_insight=ai_insight,

                recommendation_type=(
                    "HYBRID_AI"
                ),

                generated_at=(
                    datetime.now(
                        timezone.utc
                    )
                ),
                daily_goal_tasks=
                    mission[
                        "daily_goal_tasks"
                    ],

                daily_goal_questions=
                    mission[
                        "daily_goal_questions"
                    ],

                daily_goal_minutes=
                    mission[
                        "daily_goal_minutes"
                    ],

                mission_completed=False,
            )
        )

        db.add(snapshot_entry)

        db.flush()

        # =====================================================
        # 11. FORCE CLEANUP
        # =====================================================

        if force:

            db.query(DailyTask).filter(

                DailyTask.task_date
                == date.today()

            ).delete()

        # =====================================================
        # 12. CREATE TASKS
        # =====================================================

        created_tasks = []

        for task_data in mission["tasks"]:

            task = DailyTask(

                snapshot_id=snapshot_entry.id,

                task_type=task_data.get(
                    "task_type",
                    "practice",
                ),

                priority=task_data.get(
                    "priority",
                    "medium",
                ),

                subject_name=task_data.get(
                    "subject_name"
                ),

                topic_name=task_data.get(
                    "topic_name"
                ),

                questions=task_data.get(
                    "questions",
                    10,
                ),

                reason=(
                    RecommendationEngineV2
                    .normalize_reason(
                        task_data.get(
                            "strategic_reasons"
                        )
                    )
                ),

                recommended_mode=task_data.get(
                    "recommended_mode"
                ),

                review_reason=(
                    RecommendationEngineV2
                    .normalize_reason(
                        task_data.get(
                            "strategic_reasons"
                        )
                    )
                ),

                strategic_reason=(
                    RecommendationEngineV2
                    .normalize_reason(
                        task_data.get(
                            "strategic_reasons"
                        )
                    )
                ),

                urgency_level="normal",

                estimated_effort=task_data.get(
                    "estimated_effort",
                    30,
                ),

                cognitive_load=task_data.get(
                    "cognitive_load",
                    "medium",
                ),
                topic_id=task_data.get(
                    "topic_id"
                ),

                task_date=date.today(),
            )

            db.add(task)

            created_tasks.append(task)

        # =====================================================
        # 13. TELEMETRY
        # =====================================================

        try:

            TelemetryService.log_ai_usage(
                db,
                snapshot_entry.id,
                usage,
                latency,
            )

            TelemetryService.track_generation_quality(
                db,
                snapshot_entry.id,
                len(created_tasks),
            )

        except Exception as e:

            print(
                f"[AdaptivePlanning] "
                f"Telemetry error: {str(e)}"
            )

        # =====================================================
        # 14. COMMIT
        # =====================================================

        db.commit()

        metrics = {

            "coverage": (
                coverage_data.get(
                    "coverage_percentage",
                    0,
                )
            ),

            "retention": (
                coverage_data.get(
                    "average_retention",
                    0,
                )
            ),

            "mastery": (
                coverage_data.get(
                    "average_mastery",
                    0,
                )
            ),

            "backlog": (
                coverage_data.get(
                    "backlog_score",
                    0,
                )
            ),
        }

        # =====================================================
        # 15. RESPONSE
        # =====================================================
        coach_insights = (

            CoachEngine
            .generate_coach_insight(
                adherence=adherence,
                strategy=strategy,
                metrics=metrics,
            )
        )
        return {

            "success": True,

            "snapshot_id":
                snapshot_entry.id,

            "tasks_count":
                len(created_tasks),

            "planning_mode":
                planning_mode.value,

            "briefing":
                briefing,

            "ai_insight":
                ai_insight,

            "candidate_tasks":
                len(candidate_tasks),

            "validated_tasks":
                len(validated_tasks),

            "latency_ms":
                latency,
            "coach_insights":
                coach_insights,
             "mission":
                mission,

            "adherence":
                adherence,

            "strategy":
                strategy,   
            }
