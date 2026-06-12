from sqlalchemy.orm import Session
from sqlalchemy import func

from app.modules.exams.models.exam_profile import (
    ExamRole,
    ExamSubject,
    ExamTopic,
)

from app.modules.curriculum.models.curriculum import (
    Subject,
    Topic,
)

from app.modules.recommendation.services.gemini_provider import (
    GeminiProvider,
)


class ExamStrategyService:

    @staticmethod
    async def generate_role_strategy(
        db: Session,
        role_id: int,
    ):

        role = (
            db.query(ExamRole)
            .filter(ExamRole.id == role_id)
            .first()
        )

        if not role:
            raise Exception("Cargo não encontrado.")

        provider = GeminiProvider()

        # =====================================================
        # SUBJECTS
        # =====================================================

        exam_subjects = (
            db.query(ExamSubject)
            .filter(
                ExamSubject.role_id == role_id
            )
            .all()
        )

        for exam_subject in exam_subjects:

            subject = (
                db.query(Subject)
                .filter(
                    Subject.id == exam_subject.subject_id
                )
                .first()
            )

            if not subject:
                continue

            subject_strategy = (
                await provider.generate_subject_strategy(
                    role_name=role.name,
                    subject_name=subject.name,
                )
            )

            exam_subject.importance_weight = (
                subject_strategy.get(
                    "importance_weight",
                    1.0,
                )
            )

            exam_subject.strategic_priority = (
                subject_strategy.get(
                    "strategic_priority",
                    1.0,
                )
            )

            exam_subject.recommended_focus = (
                subject_strategy.get(
                    "recommended_focus",
                    None,
                )
            )

        db.commit()

        # =====================================================
        # TOPICS
        # =====================================================

        exam_topics = (
            db.query(ExamTopic)
            .filter(
                ExamTopic.role_id == role_id
            )
            .all()
        )

        for exam_topic in exam_topics:

            topic = (
                db.query(Topic)
                .filter(
                    Topic.id == exam_topic.topic_id
                )
                .first()
            )

            if not topic:
                continue

            topic_strategy = (
                await provider.generate_topic_strategy(
                    role_name=role.name,
                    topic_name=topic.name,
                )
            )

            exam_topic.importance_weight = (
                topic_strategy.get(
                    "importance_weight",
                    1.0,
                )
            )

            exam_topic.frequency_weight = (
                topic_strategy.get(
                    "frequency_weight",
                    1.0,
                )
            )

            exam_topic.roi_score = (
                topic_strategy.get(
                    "roi_score",
                    1.0,
                )
            )

            exam_topic.difficulty_weight = (
                topic_strategy.get(
                    "difficulty_weight",
                    1.0,
                )
            )

            exam_topic.board_relevance = (
                topic_strategy.get(
                    "board_relevance",
                    1.0,
                )
            )

            exam_topic.recommended_mode = (
                topic_strategy.get(
                    "recommended_mode",
                    "mixed",
                )
            )

            exam_topic.review_frequency = (
                topic_strategy.get(
                    "review_frequency",
                    7,
                )
            )

        db.commit()

        return {
            "success": True,
            "role_id": role_id,
            "subjects_updated": len(exam_subjects),
            "topics_updated": len(exam_topics),
        }