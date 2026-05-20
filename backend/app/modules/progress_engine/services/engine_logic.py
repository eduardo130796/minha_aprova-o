import math
from datetime import datetime, timezone

class EngineLogic:
    @staticmethod
    def calculate_retention(
        last_studied_at: datetime,
        domain_score: float,
        total_questions: int = 0
    ) -> float:

        # =========================
        # NEW TOPICS
        # =========================

        if total_questions == 0:
            return 0.0

        # =========================
        # NEVER STUDIED
        # =========================

        if not last_studied_at:
            return 0.0

        now = datetime.now(timezone.utc)

        if last_studied_at.tzinfo is None:

            last_studied_at = (
                last_studied_at.replace(
                    tzinfo=timezone.utc
                )
            )

        days_passed = (
            now - last_studied_at
        ).total_seconds() / (
            24 * 3600
        )

        volume_factor = min(
            total_questions / 40,
            1
        )

        strength = max(

            (
                domain_score * 0.05
                +
                volume_factor * 4
            ),

            1.2

        )

        retention = math.exp(
            -days_passed / strength
        )

        return round(
            retention * 100,
            1
        )

    @staticmethod
    def calculate_strategic_priority(
        domain_score: float,
        retention_score: float,
        mastery_score: float,
        backlog_score: float,
        topic_weight: float = 1.0
    ) -> dict:
        domain_factor = (
            100 - domain_score
        ) / 100

        retention_factor = (
            100 - retention_score
        ) / 100

        mastery_factor = (
            100 - mastery_score
        ) / 100

        backlog_factor = min(
            backlog_score / 10,
            1
        )

        weights = {

            "domain_weight": 0.30,

            "retention_weight": 0.25,

            "mastery_weight": 0.20,

            "backlog_weight": 0.15,

            "edital_weight": 0.10

        }

        score = (

            domain_factor *
            weights["domain_weight"]

            +

            retention_factor *
            weights["retention_weight"]

            +

            mastery_factor *
            weights["mastery_weight"]

            +

            backlog_factor *
            weights["backlog_weight"]

            +

            (topic_weight / 5) *
            weights["edital_weight"]

        )

        
        return {
            "score": round(score * 100, 1),
            "factors": {

                "domain_impact": round(
                    domain_factor *
                    weights["domain_weight"] * 100,
                    1
                ),

                "retention_impact": round(
                    retention_factor *
                    weights["retention_weight"] * 100,
                    1
                ),

                "mastery_impact": round(
                    mastery_factor *
                    weights["mastery_weight"] * 100,
                    1
                ),

                "backlog_impact": round(
                    backlog_factor *
                    weights["backlog_weight"] * 100,
                    1
                ),

                "importance_impact": round(
                    topic_weight *
                    weights["edital_weight"] * 100,
                    1
                )

            }
        }

    @staticmethod
    def calculate_mastery(
        domain_score: float,
        retention_score: float,
        total_questions: int
    ) -> float:

        # =========================
        # VOLUME SCORE
        # =========================

        volume_score = min(
            total_questions / 50,
            1
        ) * 100

        # =========================
        # MASTERY
        # =========================

        mastery = (

            domain_score * 0.70 +

            retention_score * 0.20 +

            volume_score * 0.10

        )
        if total_questions < 5:
            mastery *= 0.7
        return round(
            min(mastery, 100),
            1
        )
