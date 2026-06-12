import math

from datetime import (
    datetime,
    timezone,
)


class EngineLogic:
    
    # =========================================================
    # STATUS CONSTANTS
    # =========================================================

    NEW = "NEW"
    LEARNING = "LEARNING"
    REVIEW = "REVIEW"
    MASTERED = "MASTERED"
    OVERDUE = "OVERDUE"

    STATUS_MAP = {
        NEW: "não iniciado",
        LEARNING: "em andamento",
        REVIEW: "revisando",
        MASTERED: "dominado",
        OVERDUE: "crítico"
    }


    # =========================================================
    # UTC NOW
    # =========================================================

    @staticmethod
    def utc_now():

        return datetime.now(
            timezone.utc
        )

    # =========================================================
    # STABILITY
    # =========================================================

    @staticmethod
    def calculate_stability(
        mastery_score: float,
        total_questions: int,
        review_count: int = 0,
    ) -> float:

        mastery_bonus = (
            mastery_score / 20
        )

        question_bonus = math.log(
            total_questions + 1,
            10,
        )

        review_bonus = math.log(
            review_count + 1,
            2,
        )

        stability = (

            2
            +
            mastery_bonus
            +
            question_bonus
            +
            review_bonus
        )

        return max(
            stability,
            1.5,
        )

    # =========================================================
    # RETENTION
    # =========================================================

    @staticmethod
    def calculate_retention(
        last_studied_at: datetime,
        mastery_score: float,
        total_questions: int = 0,
        review_count: int = 0,
    ) -> float:

        # =====================================================
        # NEW TOPICS
        # =====================================================

        if total_questions <= 0:
            return 0.0

        # =====================================================
        # NEVER STUDIED
        # =====================================================

        if not last_studied_at:
            return 0.0

        now = EngineLogic.utc_now()

        if last_studied_at.tzinfo is None:

            last_studied_at = (
                last_studied_at.replace(
                    tzinfo=timezone.utc
                )
            )

        elapsed_days = (

            now - last_studied_at

        ).total_seconds() / (
            24 * 3600
        )

        stability = (
            EngineLogic
            .calculate_stability(
                mastery_score=mastery_score,
                total_questions=total_questions,
                review_count=review_count,
            )
        )

        decay = math.exp(
            -elapsed_days / stability
        )

        retention = decay * 100

        return round(
            min(
                retention,
                100,
            ),
            1,
        )

    # =========================================================
    # MASTERY
    # =========================================================

    @staticmethod
    def calculate_mastery(
        accuracy_score: float,
        retention_score: float,
        total_questions: int,
        study_count: int = 0,
        review_count: int = 0,
    ) -> float:

        # =====================================================
        # QUESTION VOLUME
        # =====================================================

        volume_score = min(
            total_questions / 80,
            1,
        ) * 100

        # =====================================================
        # CONSERVATIVE REPETITION BONUS
        # log1p(reviews + study_count) * factor (approx 7.0 for ~20 max)
        # =====================================================

        repetition_bonus = min(
            math.log1p(review_count + study_count) * 7.5,
            15,
        )

        # =====================================================
        # MASTERY
        # =====================================================

        mastery = (

            accuracy_score * 0.50

            +

            retention_score * 0.30

            +

            volume_score * 0.15

            +

            repetition_bonus
        )

        # =====================================================
        # EARLY PENALTY
        # =====================================================

        if total_questions < 10:

            mastery *= 0.7

        elif total_questions < 25:

            mastery *= 0.85

        return round(
            min(
                mastery,
                100,
            ),
            1,
        )

    # =========================================================
    # STATUS DETERMINATION
    # =========================================================

    @staticmethod
    def determine_status(
        mastery_score: float,
        retention_score: float,
        total_questions: int,
        study_count: int,
        next_review_at: datetime = None,
    ) -> str:

        # 1. NEW
        if total_questions <= 0:
            return EngineLogic.NEW

        # 2. OVERDUE
        if next_review_at:
            now = EngineLogic.utc_now()
            if next_review_at.tzinfo is None:
                next_review_at = next_review_at.replace(tzinfo=timezone.utc)
            
            if next_review_at < now:
                return EngineLogic.OVERDUE

        # 3. MASTERED
        # Criteria: mastery >= 80, retention >= 70, questions >= 60, study_count >= 3
        if (
            mastery_score >= 80
            and retention_score >= 70
            and total_questions >= 60
            and study_count >= 3
        ):
            return EngineLogic.MASTERED

        # 4. REVIEW
        # Criteria: mastery >= 70, retention < 70
        if mastery_score >= 70 and retention_score < 70:
            return EngineLogic.REVIEW

        # 5. LEARNING
        return EngineLogic.LEARNING

    # =========================================================
    # TRANSLATION
    # =========================================================

    @staticmethod
    def translate_status(status_key: str) -> str:
        return EngineLogic.STATUS_MAP.get(status_key, "não iniciado")

    # =========================================================
    # BACKLOG
    # =========================================================

    @staticmethod
    def calculate_backlog(
        next_review_at: datetime,
    ) -> float:

        if not next_review_at:
            return 0

        now = EngineLogic.utc_now()

        overdue_days = max(

            (
                now - next_review_at
            ).days,

            0,
        )

        backlog = min(
            overdue_days * 4,
            100,
        )

        return round(
            backlog,
            1,
        )

    # =========================================================
    # REVIEW INTERVAL
    # =========================================================

    @staticmethod
    def calculate_review_interval(
        mastery_score: float,
        retention_score: float,
        review_count: int,
        review_type: str,
    ) -> int:

        base_map = {

            "SHORT": 1,

            "MEDIUM": 5,

            "LONG": 15,
        }

        base_days = base_map.get(
            review_type,
            3,
        )

        multiplier = 1

        if mastery_score >= 80:
            multiplier += 1.8

        elif mastery_score >= 60:
            multiplier += 1.0

        if retention_score >= 75:
            multiplier += 0.8

        multiplier += min(
            review_count * 0.08,
            1.5,
        )

        return max(
            int(base_days * multiplier),
            1,
        )
    

        # =========================================================
    # STRATEGIC PRIORITY
    # =========================================================

    @staticmethod
    def calculate_strategic_priority(
        domain_score: float,
        retention_score: float,
        mastery_score: float,
        backlog_score: float,
        status: str = "NEW",
        temporal_pressure: float = 1.0,
        last_studied_at: datetime = None,
        topic_weight: float = 1.0,
    ):

        domain_gap = 100 - domain_score

        retention_gap = 100 - retention_score

        mastery_gap = 100 - mastery_score

        # Base Score (0-100)
        base_score = (

            domain_gap * 0.30

            +

            retention_gap * 0.25

            +

            mastery_gap * 0.30

            +

            backlog_score * 0.15

        )

        # Apply Topic Weight
        base_score *= topic_weight

        # Apply Temporal Pressure (Multiplier)
        score = base_score * temporal_pressure

        # Apply Status Bonus (Additive)
        if status == EngineLogic.OVERDUE:
            score += 30

        elif status == EngineLogic.REVIEW:
            score += 15

        elif status == EngineLogic.NEW:
            score += 10

        elif status == EngineLogic.MASTERED:
            score -= 20

        # Apply Recency Penalty (Selective reduction)
        if last_studied_at:
            now = EngineLogic.utc_now()
            if last_studied_at.tzinfo is None:
                last_studied_at = last_studied_at.replace(tzinfo=timezone.utc)
            
            days_since = (now - last_studied_at).days
            if days_since <= 1:
                score *= 0.5 # 50% penalty
            elif days_since <= 2:
                score *= 0.7 # 30% penalty

        # Clamp result
        score = min(
            max(score, 0),
            100,
        )

        return {
            "score": round(score, 1),
            "factors": {
                "domain_gap": round(domain_gap, 1),
                "retention_gap": round(retention_gap, 1),
                "mastery_gap": round(mastery_gap, 1),
                "backlog": round(backlog_score, 1),
                "temporal_pressure": round(temporal_pressure, 2),
                "status_bonus": 30 if status == EngineLogic.OVERDUE else (15 if status == EngineLogic.REVIEW else (10 if status == EngineLogic.NEW else (-20 if status == EngineLogic.MASTERED else 0))),
                "weight": round(topic_weight, 1),
            },
        }

    @staticmethod
    def calculate_initial_priority(
        importance_weight: float = 1.0,
        frequency_weight: float = 1.0,
        roi_score: float = 1.0,
        temporal_pressure: float = 1.0,
    ) -> float:

        priority_score = 50

        priority_score += (importance_weight or 1) * 5
        priority_score += (frequency_weight or 1) * 5
        priority_score += (roi_score or 1) * 5

        priority_score *= temporal_pressure

        return round(min(priority_score, 90), 2)