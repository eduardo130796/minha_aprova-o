from datetime import (
    datetime,
    timezone,
)

from typing import (
    Dict,
    List,
    Optional,
)

from sqlalchemy.orm import (
    Session,
)
from app.modules.recommendation.services.planning_strategy import (
    PlanningStrategy
)

from app.modules.progress_engine.models.progress import (
    TopicProgress,
)

from app.modules.curriculum.models.curriculum import (
    Topic,
)

from app.modules.exams.models.exam_profile import (
    ExamProfile,
    ExamRole,
    ExamGroup,
    ExamSubject,
    ExamTopic,
)

from app.modules.study.models.study_session import (
    StudySession,
)
from collections import defaultdict
from app.modules.recommendation.models.daily_task import (
    DailyTask,
)

from app.modules.recommendation.models.recommendation_snapshot import (
    RecommendationSnapshot,
)
from app.modules.progress_engine.services.engine_logic import (
    EngineLogic
)


class RecommendationEngineV2:

    # =========================================================
    # DATETIME HELPERS
    # =========================================================

    @staticmethod
    def utc_now():

        return datetime.now(
            timezone.utc
        )

    @staticmethod
    def utc_today():

        return (
            RecommendationEngineV2
            .utc_now()
            .date()
        )

    # =========================================================
    # ACTIVE EXAM
    # =========================================================

    @staticmethod
    def get_active_exam(
        db: Session,
    ) -> Optional[ExamProfile]:

        return (

            db.query(
                ExamProfile
            )

            .order_by(
                ExamProfile.exam_date.asc()
            )

            .first()
        )

    # =========================================================
    # ACTIVE ROLE
    # =========================================================

    @staticmethod
    def get_active_role(
        db: Session,
    ) -> Optional[ExamRole]:

        exam = (
            RecommendationEngineV2
            .get_active_exam(db)
        )

        if not exam:
            return None

        return (

            db.query(
                ExamRole
            )

            .filter(
                ExamRole.exam_id == exam.id
            )

            .first()
        )

    # =========================================================
    # EXAM TOPIC STRATEGY
    # =========================================================

    @staticmethod
    def get_exam_topic_strategy(
        db: Session,
        role_id: int,
        topic_id: int,
    ) -> Optional[ExamTopic]:

        return (

            db.query(
                ExamTopic
            )

            .filter(
                ExamTopic.role_id == role_id,
                ExamTopic.topic_id == topic_id,
            )

            .first()
        )

    # =========================================================
    # EXAM SUBJECT STRATEGY
    # =========================================================

    @staticmethod
    def get_exam_subject_strategy(
        db: Session,
        role_id: int,
        subject_id: int,
    ) -> Optional[ExamSubject]:

        return (

            db.query(
                ExamSubject
            )

            .filter(
                ExamSubject.role_id == role_id,
                ExamSubject.subject_id == subject_id,
            )

            .first()
        )

    # =========================================================
    # GROUP MULTIPLIER
    # =========================================================

    @staticmethod
    def get_group_multiplier(
        exam_subject: Optional[ExamSubject],
    ) -> float:

        if not exam_subject:
            return 1.0

        group = exam_subject.group

        if not group:
            return 1.0

        return (
            group.priority_multiplier
            or 1.0
        )

    # =========================================================
    # TEMPORAL PRESSURE
    # =========================================================

    @staticmethod
    def calculate_temporal_pressure(
        exam_date,
    ) -> float:

        if not exam_date:
            return 1.0

        remaining_days = (
            exam_date
            -
            RecommendationEngineV2
            .utc_today()
        ).days

        if remaining_days <= 15:
            return 3.0

        if remaining_days <= 30:
            return 2.4

        if remaining_days <= 60:
            return 1.8

        if remaining_days <= 120:
            return 1.4

        return 1.0

    # =========================================================
    # RETENTION SCORE
    # =========================================================

    
    # =========================================================
    # WEAKNESS SCORE
    # =========================================================
    @staticmethod
    def build_review_task(
        review,
        topic,
        progress,
    ):

        urgency = "medium"

        if progress.retention_score <= 50:
            urgency = "high"

        elif progress.retention_score <= 70:
            urgency = "medium"

        else:
            urgency = "low"

        questions = 10

        if review.review_type.value == "medium":
            questions = 15

        elif review.review_type.value == "long":
            questions = 20

        return {

            "task_type": "review",

            "priority": urgency,

            "priority_score": (
                100 - progress.retention_score
            ),

            "subject_name": (
                topic.subject.name
            ),

            "topic_name": (
                topic.name
            ),

            "topic_id": (
                topic.id
            ),

            "questions": questions,

            "recommended_mode": (
                "error_revision"
            ),

            "estimated_effort": 20,

            "cognitive_load": "low",

            "reason": (
                "Revisão programada "
                "para manutenção de retenção"
            ),
        }
    
    @staticmethod



    # =========================================================
    # TASK TYPE
    # =========================================================

    @staticmethod
    def determine_task_type(
        progress: TopicProgress,
    ) -> str:

        total_questions = (
            progress.total_questions
            or 0
        )

        mastery = (
            progress.mastery_score
            or 0
        )

        retention = (
            progress.retention_score
            or 0
        )

        now = (
            RecommendationEngineV2
            .utc_now()
        )

        if total_questions == 0:
            return "study"

        if (
            progress.next_review_at
            and
            progress.next_review_at
            <= now
        ):

            return "review"

        if retention < 60:
            return "review"

        if mastery < 75:
            return "practice"

        return "practice"

    # =========================================================
    # DIVERSIFICATION
    # =========================================================

    @staticmethod
    def get_planning_strategy(
        role
    ):

        return (
            PlanningStrategy
            .calculate_exam_pressure(
                role.exam.exam_date
                if role.exam
                else None
            )
        )

    

    @staticmethod
    def apply_diversification(
        items: List[Dict],
        max_per_subject: int = 2,
    ) -> List[Dict]:

        buckets = defaultdict(list)

        # ==========================================
        # GROUP BY SUBJECT
        # ==========================================

        for item in items:

            subject = item.get(
                "subject_name",
                "Geral"
            )

            if len(
                buckets[subject]
            ) >= max_per_subject:

                continue

            buckets[subject].append(item)

        # ==========================================
        # ROUND ROBIN
        # ==========================================

        diversified = []

        while buckets:

            empty_subjects = []

            for subject, subject_items in buckets.items():

                if not subject_items:

                    empty_subjects.append(
                        subject
                    )

                    continue

                diversified.append(
                    subject_items.pop(0)
                )

            for subject in empty_subjects:

                buckets.pop(
                    subject,
                    None
                )

        return diversified

    # =========================================================
    # REASONS
    # =========================================================

    @staticmethod
    def generate_reason(
        progress: TopicProgress,
    ) -> List[str]:

        reasons = []

        if (
            (progress.total_questions or 0)
            == 0
        ):

            reasons.append(
                "Questões exploratórias"
            )

        if (
            progress.next_review_at
            and
            progress.next_review_at
            <
            RecommendationEngineV2
            .utc_now()
        ):

            reasons.append(
                "Revisão vencida"
            )

        if (
            (progress.mastery_score or 0)
            < 50
        ):

            reasons.append(
                "Baixo domínio"
            )

        if (
            (progress.retention_score or 0)
            < 40
        ):

            reasons.append(
                "Risco de esquecimento"
            )

        if (
            (progress.backlog_score or 0)
            > 15
        ):

            reasons.append(
                "Backlog acumulado"
            )

        if not reasons:

            reasons.append(
                "Manutenção estratégica"
            )

        return reasons

    # =========================================================
    # NORMALIZE REASON
    # =========================================================

    @staticmethod
    def normalize_reason(
        reason,
    ):

        if isinstance(
            reason,
            list,
        ):

            return (
                " • ".join(reason)
            )

        return reason or ""

    # =========================================================
    # TASK RECONCILIATION
    # =========================================================
    # =========================================================
    # BUILD TASK PAYLOAD
    # =========================================================

    @staticmethod
    def build_candidate_task(
        progress: TopicProgress,
        priority_score: float,
        topic: Topic,
        exam_topic: Optional[ExamTopic],
        strategy
    ) -> Dict:

        task_type = (
            RecommendationEngineV2
            .determine_task_type(progress)
        )

        mastery = (
            progress.mastery_score
            or 0
        )

        retention = (
            progress.retention_score
            or 0
        )

        if task_type == "study":

            recommended_mode = (
                "guided_questions"
            )

        elif task_type == "review":

            recommended_mode = (
                "error_revision"
            )

        else:

            recommended_mode = (
                "intensive_questions"
            )

        cognitive_load = "medium"

        if mastery < 40:
            cognitive_load = "high"

        elif mastery > 75:
            cognitive_load = "low"

        estimated_effort = 30

        if task_type == "review":
            estimated_effort = 20

        elif task_type == "practice":
            estimated_effort = 40

        questions = strategy[
            "questions_per_task"
        ]

        if task_type == "practice":

            questions = int(
                questions * 1.2
            )

        elif task_type == "review":

            questions = int(
                questions * 0.8
            )

        elif task_type == "study":

            questions = int(
                questions * 1.0
            )

        return {

            "topic_id":
                topic.id,

            "subject_id":
                topic.subject_id,

            "subject_name":
                (
                    topic.subject.name
                    if topic.subject
                    else "Geral"
                ),

            "topic_name":
                topic.name,

            "priority_score":
                round(priority_score, 4),

            "task_type":
                task_type,

            "recommended_mode":
                recommended_mode,

            "mastery_score":
                mastery,

            "retention_score":
                retention,

            "backlog_score":
                (
                    progress.backlog_score
                    or 0
                ),

            "questions":
                questions,

            "estimated_effort":
                estimated_effort,

            "cognitive_load":
                cognitive_load,

            "strategic_reasons":
                (
                    RecommendationEngineV2
                    .generate_reason(progress)
                ),
        }

    # =========================================================
    # BALANCED SELECTION
    # =========================================================

    @staticmethod
    def balance_candidate_tasks(
        tasks: List[Dict],
        strategy: Dict,
        limit: int = 12,
        db: Session = None,
    ) -> Dict:

        if not tasks:
            return {
                "tasks": [],
                "composition": {}
            }

        # =====================================================
        # 1. CONTEXTO (COVERAGE)
        # =====================================================

        coverage_pct = 0

        if db:

            active_exam = (
                RecommendationEngineV2
                .get_active_exam(db)
            )

            if active_exam:

                from app.modules.exams.services.coverage_service import (
                    CoverageService
                )

                coverage_data = (
                    CoverageService
                    .calculate_exam_coverage(
                        db,
                        active_exam.id
                    )
                )

                coverage_pct = (
                    coverage_data.get(
                        "total_coverage_pct",
                        0
                    )
                )

        # =====================================================
        # 2. DEFINIÇÃO DE METAS FIXAS
        # =====================================================

        if coverage_pct < 30:

            target_exp = 4
            target_rev = 2
            target_prac = 0
            max_per_subject = 1

        elif coverage_pct < 70:

            target_exp = 3
            target_rev = 2
            target_prac = 1
            max_per_subject = 2

        else:

            target_exp = 2
            target_rev = 3
            target_prac = 1
            max_per_subject = 3

        # =====================================================
        # 3. ORGANIZA E SORTEIA GRUPOS
        # =====================================================

        groups = {
            "REVIEW": [],
            "CARRYOVER": [],
            "EXPANSION": [],
            "PRACTICE": [],
        }

        for task in tasks:

            group = task.get(
                "pedagogical_group",
                "EXPANSION"
            )

            if group in groups:

                groups[group].append(task)

        for g in groups:

            groups[g].sort(
                key=lambda x:
                    x.get(
                        "priority_score",
                        0
                    ),
                reverse=True
            )

        # =====================================================
        # 4. AJUSTE DE VAGAS (CARRYOVER & METAS)
        # =====================================================

        has_carry = len(groups["CARRYOVER"]) > 0

        # Se houver carryover, removemos uma vaga da Expansão ou Prática para manter missão de 6
        if has_carry:

            if target_exp > 0:
                target_exp -= 1

            elif target_prac > 0:
                target_prac -= 1

        # =====================================================
        # 5. SELEÇÃO
        # =====================================================

        selected = []
        subject_counter = {}

        composition = {
            "reviews": 0,
            "carryover": 0,
            "new_topics": 0,
            "practice": 0,
        }

        def can_add(task):

            subject = task.get(
                "subject_name",
                "Geral"
            )

            current = subject_counter.get(
                subject,
                0
            )

            return current < max_per_subject

        def register(task, comp_key):

            subject = task.get(
                "subject_name",
                "Geral"
            )

            subject_counter[subject] = (
                subject_counter.get(
                    subject,
                    0
                ) + 1
            )

            selected.append(task)

            composition[comp_key] += 1

        # 5.1 SELEÇÃO CARRYOVER (Máximo 1)
        if has_carry:

            for t in groups["CARRYOVER"]:

                if can_add(t):

                    register(t, "carryover")
                    break

        # 5.2 SELEÇÃO REVIEWS (Respeita Meta Fixa)
        rev_count = 0

        for t in groups["REVIEW"]:

            if rev_count < target_rev and can_add(t):

                register(t, "reviews")
                rev_count += 1

        # 5.3 SELEÇÃO EXPANSION
        exp_count = 0

        for t in groups["EXPANSION"]:

            if exp_count < target_exp and can_add(t):

                register(t, "new_topics")
                exp_count += 1

        # 5.4 SELEÇÃO PRACTICE
        prac_count = 0

        for t in groups["PRACTICE"]:

            if prac_count < target_prac and can_add(t):

                register(t, "practice")
                prac_count += 1

        # =====================================================
        # 6. REDISTRIBUIÇÃO DE VAGAS SOBRANTES
        # =====================================================

        # total_to_fill = 6 tarefas (metas fixas somam 6)
        total_mission_target = 6

        while len(selected) < total_mission_target:

            added_in_round = False

            # Faltou Revisão -> Slot vai para Expansão
            if rev_count < target_rev:

                for t in groups["EXPANSION"]:

                    if t not in selected and can_add(t):

                        register(t, "new_topics")
                        rev_count += 1
                        added_in_round = True
                        break

            if added_in_round: continue

            # Faltou Expansão -> Slot vai para Prática
            if exp_count < target_exp:

                for t in groups["PRACTICE"]:

                    if t not in selected and can_add(t):

                        register(t, "practice")
                        exp_count += 1
                        added_in_round = True
                        break
            
            if added_in_round: continue

            # Faltou Prática -> Slot vai para Expansão
            if prac_count < target_prac:

                for t in groups["EXPANSION"]:

                    if t not in selected and can_add(t):

                        register(t, "new_topics")
                        prac_count += 1
                        added_in_round = True
                        break

            # Se não conseguiu adicionar nada nesta rodada, interrompe
            if not added_in_round:
                break

        print(
            "PEDAGOGICAL MISSION COMPOSITION:",
            composition
        )

        print(
            "SUBJECT DISTRIBUTION:",
            subject_counter
        )

        return {
            "tasks": selected,
            "composition": composition,
        }

    # =========================================================
    # GENERATE CANDIDATE TASKS
    # =========================================================
    @staticmethod
    def generate_candidate_tasks(
        db: Session,
        role_id: int,
        limit: int = 20,
    ) -> List[Dict]:

        role = (

            db.query(
                ExamRole
            )

            .filter(
                ExamRole.id == role_id
            )

            .first()
        )

        if not role:
            return []
        
        strategy = (
            PlanningStrategy
            .calculate_exam_pressure(
                role.exam.exam_date
                if role.exam
                else None
            )
        )

        limit = max(

            6,

            (
                strategy[
                    "subjects_per_day"
                ]

                *

                3
            )
        )

        temporal_pressure = (
            RecommendationEngineV2
            .calculate_temporal_pressure(
                role.exam.exam_date
                if role.exam
                else None
            )
        )

        exam_topics = (

            db.query(
                ExamTopic
            )

            .filter(
                ExamTopic.role_id == role_id
            )

            .all()
        )

        ranked_tasks = []

        today_completed_topics = (

            db.query(
                DailyTask.topic_id
            )

            .filter(
                DailyTask.completed == True
            )

            .filter(
                DailyTask.task_date
                ==
                RecommendationEngineV2.utc_today()
            )

            .all()
        )

        today_completed_topics = {

            t[0]
            for t in today_completed_topics
        }

        for exam_topic in exam_topics:

            topic = exam_topic.topic

            if not topic:
                continue

            if topic.id in today_completed_topics:
                continue

            progress = (

                db.query(
                    TopicProgress
                )

                .filter(
                    TopicProgress.topic_id
                    == topic.id
                )

                .first()
            )

            # =====================================================
            # BOOTSTRAP MODE
            # =====================================================

            if not progress:

                priority_score = EngineLogic.calculate_initial_priority(
                    importance_weight=exam_topic.importance_weight,
                    frequency_weight=exam_topic.frequency_weight,
                    roi_score=exam_topic.roi_score,
                    temporal_pressure=temporal_pressure
                )

                ranked_tasks.append({

                    "topic_id":
                        topic.id,

                    "subject_id":
                        topic.subject_id,

                    "subject_name":
                        (
                            topic.subject.name
                            if topic.subject
                            else "Geral"
                        ),

                    "topic_name":
                        topic.name,

                    "priority_score":
                        round(priority_score, 2),

                    "task_type":
                        "study",

                    "pedagogical_group":
                        "EXPANSION",

                    "recommended_mode":
                        (
                            exam_topic.recommended_mode
                            or "guided_questions"
                        ),

                    "mastery_score":
                        0,

                    "retention_score":
                        70,

                    "backlog_score":
                        0,

                    "questions":
                        strategy["questions_per_task"],

                    "estimated_effort":
                        int(
                            strategy["daily_target_minutes"]
                            /
                            strategy["subjects_per_day"]
                        ),

                    "cognitive_load":
                        "medium",

                    "strategic_reasons": [
                        "Novo tópico",
                        "Sem progresso registrado",
                        "Mapeamento inicial via questões",
                    ],
                })

                continue
            # =====================================================
            # NORMAL PRIORITY
            # =====================================================

            priority_data = (
                EngineLogic
                .calculate_strategic_priority(
                    domain_score=progress.domain_score or 0,
                    retention_score=progress.retention_score or 0,
                    mastery_score=progress.mastery_score or 0,
                    backlog_score=progress.backlog_score or 0,
                    status=progress.status or "NEW",
                    temporal_pressure=temporal_pressure,
                    last_studied_at=progress.last_studied_at,
                    topic_weight=1.0
                )
            )

            priority_score = priority_data["score"]

            # ==========================================
            # CLASSIFICAÇÃO PEDAGÓGICA
            # ==========================================

            if progress.status == "OVERDUE":

                group = "REVIEW"

            elif (progress.total_questions or 0) == 0:

                group = "EXPANSION"

            else:

                group = "PRACTICE"

            # Update DB to keep it in sync (Selection module can still update state)
            progress.strategic_priority = priority_score
            db.add(progress)
            db.flush()

            candidate = (

                RecommendationEngineV2
                .build_candidate_task(
                    progress=progress,
                    priority_score=priority_score,
                    topic=topic,
                    exam_topic=exam_topic,
                    strategy=strategy,
                )
            )
            candidate["pedagogical_group"] = group

            ranked_tasks.append(
                candidate
            )

        # =========================================================
        # SORT GLOBAL
        # =========================================================

        ranked_tasks = sorted(

            ranked_tasks,

            key=lambda x: (
                x["priority_score"]
            ),

            reverse=True,
        )

        # =========================================================
        # BALANCED DISTRIBUTION
        # =========================================================

        balance_result = (

            RecommendationEngineV2
            .balance_candidate_tasks(
                ranked_tasks,
                strategy=strategy,
                limit=limit,
                db=db,
            )
        )
        balanced = balance_result["tasks"]

        print(
            "RANKED TASKS:",
            len(ranked_tasks)
        )

        print("EXAM_TOPICS:", len(exam_topics))
        print("RANKED_TASKS:", len(ranked_tasks))
        print("BALANCED_TASKS:", len(balanced))
        return balanced
    

    # =========================================================
    # BUILD AI CONTEXT
    # =========================================================

    @staticmethod
    def build_ai_context(
        db: Session,
        role_id: int,
        candidate_tasks: List[Dict],
    ) -> Dict:

        role = (

            db.query(
                ExamRole
            )

            .filter(
                ExamRole.id == role_id
            )

            .first()
        )

        return {

            "role": (
                role.name
                if role
                else None
            ),

            "candidate_tasks":
                candidate_tasks,

            "generated_at":
                (
                    RecommendationEngineV2
                    .utc_now()
                    .isoformat()
                ),

            "total_candidates":
                len(candidate_tasks),

            "strategy": {

                "planner_mode":
                    "HYBRID_AI_PLANNING",

                "objective":
                    "Maximizar aprovação com equilíbrio entre retenção, prática e ROI estratégico.",

                "rules": [

                    "Evitar hiperfoco",

                    "Garantir diversidade",

                    "Equilibrar revisão e avanço",

                    "Priorizar tópicos críticos",

                    "Controlar carga cognitiva",
                ],
            },
        }