from datetime import datetime, timezone


class PlanningStrategy:

    @staticmethod
    def calculate_exam_pressure(
        exam_date
    ):

        if not exam_date:

            return {

                "mode": "normal",

                "days_remaining": None,

                "subjects_per_day": 3,

                "questions_per_task": 10,

                "review_ratio": 0.30,

                "practice_ratio": 0.40,

                "theory_ratio": 0.30,

                "daily_target_minutes": 120,
            }

        now = datetime.now(
                timezone.utc
            ).date()

        days_remaining = (
                exam_date - now
            ).days

        # =====================================================
        # LONG TERM
        # =====================================================

        if days_remaining >= 180:

            return {

                "mode": "foundation",

                "days_remaining":
                    days_remaining,

                "subjects_per_day": 3,

                "questions_per_task": 15,

                "review_ratio": 0.20,
                "practice_ratio": 0.60,
                "theory_ratio": 0.20,

                "daily_target_minutes": 120,
            }

        # =====================================================
        # EXPANSION
        # =====================================================

        if days_remaining >= 120:

            return {

                "mode": "expansion",

                "days_remaining":
                    days_remaining,

                "subjects_per_day": 4,

                "questions_per_task": 20,

                "review_ratio": 0.25,
                "practice_ratio": 0.65,
                "theory_ratio": 0.10,

                "daily_target_minutes": 180,
            }

        # =====================================================
        # ACCELERATION
        # =====================================================

        if days_remaining >= 60:

            return {

                "mode": "acceleration",

                "days_remaining":
                    days_remaining,

                "subjects_per_day": 5,

                "questions_per_task": 25,

                "review_ratio": 0.35,
                "practice_ratio": 0.60,
                "theory_ratio": 0.05,

                "daily_target_minutes": 240,
            }

        # =====================================================
        # INTENSIVE REVIEW
        # =====================================================

        if days_remaining >= 30:

            return {

                "mode": "intensive_review",

                "days_remaining":
                    days_remaining,

                "subjects_per_day": 6,

                "questions_per_task": 35,

                "review_ratio": 0.55,
                "practice_ratio": 0.40,
                "theory_ratio": 0.05,

                "daily_target_minutes": 300,
            }

        # =====================================================
        # SURVIVAL MODE
        # =====================================================

        return {

            "mode": "survival",

            "days_remaining":
                days_remaining,

            "subjects_per_day": 7,

            "questions_per_task": 45,

            "review_ratio": 0.60,
            "practice_ratio": 0.38,
            "theory_ratio": 0.02,

            "daily_target_minutes": 360,
        }