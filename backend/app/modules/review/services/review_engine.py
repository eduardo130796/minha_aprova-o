from datetime import (
    datetime,
    timedelta,
    timezone,
)

from sqlalchemy.orm import Session

from app.modules.progress_engine.models.progress import (
    Review,
    ReviewStatus,
    ReviewType,
    TopicProgress,
)


class ReviewEngine:

    # =====================================================
    # RETENTION STAGES
    # =====================================================

    RETENTION_STAGES = {

        0: {
            "interval": 1,
            "type": ReviewType.SHORT,
            "name": "new",
        },

        1: {
            "interval": 3,
            "type": ReviewType.SHORT,
            "name": "early",
        },

        2: {
            "interval": 7,
            "type": ReviewType.MEDIUM,
            "name": "intermediate",
        },

        3: {
            "interval": 15,
            "type": ReviewType.MEDIUM,
            "name": "strong",
        },

        4: {
            "interval": 30,
            "type": ReviewType.LONG,
            "name": "maintenance",
        },

        5: {
            "interval": 60,
            "type": ReviewType.LONG,
            "name": "maintenance_plus",
        },

        6: {
            "interval": 90,
            "type": ReviewType.LONG,
            "name": "long_term",
        },
    }

    # =====================================================
    # GENERATE REVIEW
    # =====================================================

    @staticmethod
    def generate_review(
        db: Session,
        progress: TopicProgress,
    ):

        stage = (
            progress.retention_stage or 0
        )

        config = (
            ReviewEngine
            .RETENTION_STAGES
            .get(
                stage,
                ReviewEngine
                .RETENTION_STAGES[6]
            )
        )

        interval_days = (
            config["interval"]
        )

        review_type = (
            config["type"]
        )

        # =================================================
        # EXAM PRESSURE
        # =================================================

        if progress.backlog_score >= 70:

            interval_days = max(
                1,
                interval_days // 2
            )

        # =================================================
        # NEXT REVIEW
        # =================================================

        scheduled_for = (

            datetime.now(
                timezone.utc
            )

            +

            timedelta(
                days=interval_days
            )
        )

        review = Review(

            topic_id=(
                progress.topic_id
            ),

            scheduled_for=(
                scheduled_for
            ),

            review_type=(
                review_type
            ),

            status=(
                ReviewStatus.PENDING
            ),
        )

        db.add(review)

        # =================================================
        # STAGE EVOLUTION
        # =================================================

        if stage < 6:

            progress.retention_stage += 1

        progress.review_count += 1

        progress.next_review_at = (
            scheduled_for
        )

        db.commit()

        return review
    
    @staticmethod
    def build_pending_review_tasks(
        db: Session,
    ):

        pending_reviews = (

            db.query(Review)

            .filter(
                Review.status == (
                    ReviewStatus.PENDING
                )
            )

            .filter(
                Review.scheduled_for <= (
                    datetime.now(
                        timezone.utc
                    )
                )
            )

            .all()
        )

        tasks = []

        for review in pending_reviews:

            topic = review.topic

            if not topic:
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

            if not progress:
                continue

            urgency = "medium"

            if (
                progress.retention_score
                <= 50
            ):

                urgency = "high"

            elif (
                progress.retention_score
                <= 70
            ):

                urgency = "medium"

            else:

                urgency = "low"

            questions = 10

            if (
                review.review_type
                == ReviewType.MEDIUM
            ):

                questions = 15

            elif (
                review.review_type
                == ReviewType.LONG
            ):

                questions = 20

            days_late = max(

                0,

                (
                    datetime.now(
                        timezone.utc
                    )
                    -
                    review.scheduled_for
                ).days
            )
            tasks.append({

                "task_type": "review",

                "priority": urgency,

                "priority_score":

                    (
                        100
                        -
                        progress.retention_score
                    )

                    +

                    (days_late * 5),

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
                    "Revisão automática "
                    "para manutenção "
                    "de retenção"
                ),

                "strategic_reasons": [

                    "Retenção em risco",

                    "Revisão programada",

                    "Manutenção cognitiva",
                ]
            })

        return tasks