from sqlalchemy.orm import Session

from app.modules.recommendation.models.recommendation_snapshot import (
    RecommendationSnapshot
)


class RecommendationService:

    @staticmethod
    async def get_today_focus(
        db: Session
    ):

        snapshot = (

            db.query(
                RecommendationSnapshot
            )

            .order_by(
                RecommendationSnapshot.generated_at.desc()
            )

            .first()

        )

        # =========================
        # EMPTY STATE
        # =========================

        if not snapshot:

            return {

                "daily_plan": {

                    "reviews": [],
                    "focus": [],
                    "learning": [],
                    "new_topics": [],
                    "mastered": []

                },

                "daily_workload": {
                    "tasks": []
                },

                "coverage_metrics": {},

                "velocity_metrics": {},

                "exam_metrics": {},

                "reconciliation": {},

                "ai_insight": {

                    "message":
                        (
                            "Nenhuma recomendação "
                            "gerada ainda."
                        ),

                    "strategy": "",

                    "motivation": ""

                }

            }

        # =========================
        # RESPONSE
        # =========================

        return {

            "daily_plan": {

                "reviews":
                    snapshot.focus.get(
                        "reviews",
                        []
                    ),

                "focus":
                    snapshot.focus.get(
                        "focus",
                        []
                    ),

                "learning":
                    snapshot.focus.get(
                        "learning",
                        []
                    ),

                "new_topics":
                    snapshot.focus.get(
                        "new_topics",
                        []
                    ),

                "mastered":
                    snapshot.focus.get(
                        "mastered",
                        []
                    )

            },

            "daily_workload":
                snapshot.secondary.get(
                    "daily_workload",
                    {
                        "tasks": []
                    }
                ),

            "coverage_metrics":
                snapshot.secondary.get(
                    "coverage_metrics",
                    {}
                ),

            "velocity_metrics":
                snapshot.secondary.get(
                    "velocity_metrics",
                    {}
                ),

            "exam_metrics":
                snapshot.secondary.get(
                    "exam_metrics",
                    {}
                ),

            "reconciliation":
                snapshot.secondary.get(
                    "reconciliation",
                    {}
                ),

            "ai_insight":
                snapshot.ai_insight,

            "generated_at":
                snapshot.generated_at

        }