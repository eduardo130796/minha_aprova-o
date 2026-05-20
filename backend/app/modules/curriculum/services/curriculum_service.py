from sqlalchemy.orm import Session
from sqlalchemy.orm import selectinload

from app.modules.curriculum.models.curriculum import (
    Subject,
    Topic
)
from app.modules.progress_engine.models.progress import (
    Review,
    TopicProgress,
    ReviewType,
    ReviewStatus
)
from app.common.enums.topic_status import (
    TopicStatus
)

from app.modules.progress_engine.models.progress import (
    TopicProgress,
    Review
)

from app.modules.progress_engine.services.engine_logic import (
    EngineLogic
)

from app.modules.progress_engine.services.risk_engine import (
    RiskEngine
)


class CurriculumService:

    @staticmethod
    def get_edital_completo(
        db: Session
    ):

        # =========================
        # LOAD EVERYTHING ONCE
        # =========================

        subjects = (
            db.query(Subject)
            .options(
                selectinload(
                    Subject.topics
                )
            )
            .all()
        )

        progresses = (
            db.query(TopicProgress)
            .all()
        )

        reviews = (
            db.query(Review)
            .filter(
                Review.status == ReviewStatus.PENDING
            )
            .all()
        )

        #risks_list = (
        #    RiskEngine.identify_risks(db)
        #)
        risks_list = []

        # =========================
        # MEMORY LOOKUPS
        # =========================

        progress_map = {
            p.topic_id: p
            for p in progresses
        }

        reviews_map = {}

        for review in reviews:

            reviews_map.setdefault(
                review.topic_id,
                0
            )

            reviews_map[
                review.topic_id
            ] += 1

        risks_map = {
            r["target"]: r
            for r in risks_list
        }

        # =========================
        # BUILD RESPONSE
        # =========================

        edital = []

        for subject in subjects:

            topics_data = []

            mastery_accumulator = 0

            studied_count = 0
            mastered_count = 0
            critical_count = 0

            for topic in subject.topics:

                progress = progress_map.get(
                    topic.id
                )

                pending_reviews = (
                    reviews_map.get(
                        topic.id,
                        0
                    )
                )

                risk_info = risks_map.get(
                    topic.name
                )

                if progress:

                    total_questions = (
                        progress.total_questions
                        or 0
                    )

                    total_correct = (
                        progress.total_correct
                        or 0
                    )

                    accuracy = (
                        (
                            total_correct /
                            total_questions
                        ) * 100
                        if total_questions > 0
                        else 0
                    )

                    mastery_accumulator += (
                        progress.mastery_score
                        or 0
                    )

                    if total_questions > 0:

                        studied_count += 1

                    mastery = (
                        progress.mastery_score or 0
                    )

                    if mastery >= 70:

                        mastered_count += 1

                    if mastery < 30:

                        critical_count += 1

                    priority_data = (

                        EngineLogic
                        .calculate_strategic_priority(

                            domain_score=
                                (
                                    progress.domain_score
                                    if progress else 0
                                ),

                            retention_score=
                                (
                                    progress.retention_score
                                    if progress else 0
                                ),

                            mastery_score=
                                (
                                    progress.mastery_score
                                    if progress else 0
                                ),

                            backlog_score=
                                (
                                    progress.backlog_score
                                    if progress else 0
                                ),

                            topic_weight=
                                (
                                    topic.weight or 1
                                )

                        )

                    )

                    factors = priority_data.get(
                        "factors",
                        {}
                    )

                    status = (

                        (

                            progress.status.value

                            if hasattr(
                                progress.status,
                                "value"
                            )

                            else str(
                                progress.status
                            )

                        )

                        if progress and progress.status

                        else TopicStatus.LEARNING.value

                    )


                    if risk_info:

                        status = (
                            "crítico"
                            if risk_info[
                                "severity"
                            ] == "high"
                            else "negligenciado"
                        )

                    topics_data.append({

                        "id": topic.id,

                        "name": topic.name,

                        "weight":
                            topic.weight or 1.0,

                        "domain_score":
                            round(
                                progress.domain_score or 0,
                                1
                            ),

                        "retention_score":
                            round(
                                progress.retention_score or 0,
                                1
                            ),

                        "mastery_score":
                            round(
                                progress.mastery_score or 0,
                                1
                            ),

                        "strategic_priority":
                            round(

                                priority_data.get(
                                    "score",
                                    0
                                ),

                                1

                            ),

                        "total_questions":
                            total_questions,

                        "total_correct":
                            total_correct,

                        "accuracy":
                            round(
                                accuracy,
                                1
                            ),

                        "last_studied_at":
                            (
                                progress
                                .last_studied_at
                                .isoformat()
                                if progress.last_studied_at
                                else None
                            ),

                        "status": status,

                        "pending_reviews":
                            pending_reviews,

                        "factors":
                            factors,

                        "risk_info":
                            risk_info

                    })

                else:

                    topics_data.append({

                        "id": topic.id,

                        "name": topic.name,

                        "weight":
                            topic.weight or 1.0,

                        "domain_score": 0,

                        "retention_score": 0,

                        "mastery_score": 0,

                        "strategic_priority": 0,

                        "total_questions": 0,

                        "total_correct": 0,

                        "accuracy": 0,

                        "last_studied_at": None,

                        "status":
                            TopicStatus.NEW,

                        "pending_reviews": 0,

                        "factors": {},

                        "risk_info": None

                    })

            topic_count = len(
                subject.topics
            )

            progress_pct = (
                mastery_accumulator /
                topic_count
                if topic_count > 0
                else 0
            )

            edital.append({

                "id": subject.id,

                "name": subject.name,

                "weight":
                    subject.weight or 1.0,

                "progress":
                    round(progress_pct, 1),

                "topic_count":
                    topic_count,

                "studied_count":
                    studied_count,

                "mastered_count":
                    mastered_count,

                "critical_count":
                    critical_count,

                "topics":
                    topics_data

            })

        return edital