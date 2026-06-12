from datetime import datetime, timezone, date
from typing import Dict

from sqlalchemy.orm import Session

from app.modules.exams.models.exam_profile import ExamProfile
from app.modules.progress_engine.models.progress import TopicProgress

from app.modules.exams.services.coverage_service import (
    CoverageService,
)

from app.modules.recommendation.services.learning_profile_service import (
    LearningProfileService,
)

from app.modules.recommendation.services.evaluation_service import (
    EvaluationService,
)

from app.modules.recommendation.enums.planning_mode import (
    PlanningMode,
)


class SnapshotBuilder:

    # =========================================================
    # MAIN SNAPSHOT ORCHESTRATOR
    # =========================================================

    @staticmethod
    def build_snapshot_by_mode(
        db: Session,
        planning_mode: PlanningMode,
        user_id: int = 1,
    ) -> Dict:
        """
        Multi-layer adaptive snapshot engine.

        Each planning mode receives only the
        necessary pedagogical context.

        Goals:
        - Reduce token cost
        - Improve AI focus
        - Reduce cognitive noise
        - Increase planning quality
        """

        # =====================================================
        # 1. ACTIVE EXAM
        # =====================================================

        exam = (
            db.query(ExamProfile)
            .order_by(ExamProfile.exam_date.asc())
            .first()
        )

        # =====================================================
        # SAFE FALLBACK
        # =====================================================

        if not exam:

            return {
                "mode": planning_mode.value,

                "ctx": {
                    "name": "Nenhum concurso",

                    "d_exam": 0,

                    "risk": "unknown",

                    "readiness": 0,

                    "adh": 0,
                },

                "bootstrap": {
                    "focus": (
                        "Estruturar edital e iniciar base."
                    ),

                    "coverage": 0,

                    "priority_disciplines": [],
                },
            }

        # =====================================================
        # 2. STRATEGIC SERVICES
        # =====================================================

        try:

            coverage = (
                CoverageService.calculate_exam_coverage(
                    db,
                    exam.id,
                )
                or {}
            )

        except Exception:

            coverage = {}

        try:

            profile = (
                LearningProfileService
                .get_or_create_profile(
                    db,
                    user_id,
                )
            )

        except Exception:

            profile = None

        try:

            evaluation = (
                EvaluationService.calculate_adherence(
                    db,
                    days=7,
                )
                or {}
            )

        except Exception:

            evaluation = {}

        # =====================================================
        # 3. TIME CONTEXT
        # =====================================================

        days_to_exam = 0

        try:

            if exam.exam_date:

                days_to_exam = max(
                    (
                        exam.exam_date
                        - date.today()
                    ).days,
                    0,
                )

        except Exception:

            days_to_exam = 0

        # =====================================================
        # 4. CRITICAL REVIEWS
        # =====================================================

        now = datetime.now(timezone.utc)

        try:

            overdue_reviews = (
                db.query(TopicProgress)
                .filter(
                    TopicProgress.next_review_at <= now,
                    TopicProgress.total_questions > 0,
                )
                .order_by(
                    TopicProgress
                    .strategic_priority
                    .desc()
                    .nullslast()
                )
                .limit(6)
                .all()
            )

        except Exception:

            overdue_reviews = []

        critical_reviews = []

        for progress in overdue_reviews:

            try:

                topic_name = (
                    progress.topic.name[:25]
                    if (
                        progress.topic
                        and progress.topic.name
                    )
                    else "Desconhecido"
                )

                critical_reviews.append({

                    "id": progress.topic_id,

                    "name": topic_name,

                    "m": int(
                        progress.mastery_score or 0
                    ),

                    "r": int(
                        progress.retention_score or 0
                    ),
                })

            except Exception:
                continue

        # =====================================================
        # 5. BASE CONTEXT
        # =====================================================

        base_snapshot = {

            "mode": planning_mode.value,

            "ctx": {

                "name": (
                    exam.name or "Concurso"
                )[:30],

                "d_exam": days_to_exam,

                "risk": coverage.get(
                    "risk_level",
                    "unknown",
                ),

                "readiness": coverage.get(
                    "readiness_score",
                    0,
                ),

                "adh": evaluation.get(
                    "adherence_pct",
                    0,
                ),
            }
        }

        # =====================================================
        # 6. BOOTSTRAP MODE
        # =====================================================

        if planning_mode == PlanningMode.BOOTSTRAP:

            base_snapshot["bootstrap"] = {

                "focus": (
                    "Construção de base estratégica"
                ),

                "coverage": coverage.get(
                    "total_coverage_pct",
                    0,
                ),

                "priority_disciplines": [

                    b.get("subject")

                    for b in coverage.get(
                        "bottlenecks",
                        []
                    )[:3]

                    if isinstance(b, dict)
                ],
            }

            return base_snapshot

        # =====================================================
        # 7. CALIBRATION MODE
        # =====================================================

        if planning_mode == PlanningMode.CALIBRATION:

            base_snapshot["calibration"] = {

                "fatigue": getattr(
                    profile,
                    "fatigue_threshold",
                    60,
                ),

                "practice_efficiency": getattr(
                    profile,
                    "practice_efficiency",
                    0.7,
                ),

                "critical_reviews": (
                    critical_reviews[:3]
                ),
            }

            return base_snapshot

        # =====================================================
        # 8. RECOVERY MODE
        # =====================================================

        if planning_mode == PlanningMode.RECOVERY:

            base_snapshot["recovery"] = {

                "adherence": evaluation.get(
                    "adherence_pct",
                    0,
                ),

                "fatigue": getattr(
                    profile,
                    "fatigue_threshold",
                    60,
                ),

                "focus": (
                    "Reduzir sobrecarga e recuperar constância"
                ),
            }

            return base_snapshot

        # =====================================================
        # 9. SURVIVAL MODE
        # =====================================================

        if planning_mode == PlanningMode.SURVIVAL:

            base_snapshot["survival"] = {

                "days_remaining": days_to_exam,

                "readiness": coverage.get(
                    "readiness_score",
                    0,
                ),

                "bottlenecks": (
                    coverage.get(
                        "bottlenecks",
                        []
                    )[:3]
                ),

                "blind_spots": (
                    coverage.get(
                        "top_blind_spots",
                        []
                    )[:5]
                ),
            }

            return base_snapshot

        # =====================================================
        # 10. ADAPTIVE MODE
        # =====================================================

        adaptive_snapshot = {

            **base_snapshot,

            "prof": {

                "fatigue": getattr(
                    profile,
                    "fatigue_threshold",
                    60,
                ),

                "p_eff": getattr(
                    profile,
                    "practice_efficiency",
                    0.7,
                ),

                "v_abs": getattr(
                    profile,
                    "absorption_velocity",
                    1.0,
                ),
            },

            "met": {

                "cov_t": coverage.get(
                    "total_coverage_pct",
                    0,
                ),

                "cov_r": coverage.get(
                    "relevant_coverage_pct",
                    0,
                ),

                "m_str": coverage.get(
                    "strategic_mastery_pct",
                    0,
                ),
            },

            "rev_c": critical_reviews,

            "blind": coverage.get(
                "top_blind_spots",
                [],
            ),

            "bottlenecks": coverage.get(
                "bottlenecks",
                [],
            ),
        }

        return adaptive_snapshot