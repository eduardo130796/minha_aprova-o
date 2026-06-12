from datetime import (
    datetime,
    timedelta,
    timezone
)
from app.modules.progress_engine.models.progress import (
    Review,
    TopicProgress,
    ReviewType,
    ReviewStatus,
)
from sqlalchemy.orm import (
    Session,
    joinedload
)

from app.modules.curriculum.models.curriculum import (
    Topic
)

from app.modules.progress_engine.models.progress import (
    Review
)

from app.modules.progress_engine.services.progress_service import (
    ProgressEngineService
)


class ReviewService:

    @staticmethod
    def complete_review(
        db: Session,
        review_id: int
    ):

        return (
            ProgressEngineService
            .complete_review(
                db,
                review_id
            )
        )

    @staticmethod
    def serialize_review(review):

        topic = review.topic

        subject = (
            topic.subject
            if topic else None
        )

        return {

            "id": review.id,

            "topic_id":
                review.topic_id,

            "topic_name":
                topic.name if topic else None,

            "subject_name":
                subject.name if subject else None,

            "review_type":
                review.review_type,

            "scheduled_for":
                review.scheduled_for,

            "status":
                review.status

        }

    @staticmethod
    def get_reviews_dashboard(
        db: Session
    ):

        now = datetime.now(
            timezone.utc
        )

        today_limit = (
            now + timedelta(days=1)
        )

        base_query = (
            db.query(Review)
            .options(
                joinedload(Review.topic)
                .joinedload(Topic.subject)
            )
        )

        overdue = (
            base_query
            .filter(
                Review.status == ReviewStatus.PENDING,
                Review.scheduled_for < now
            )
            .order_by(
                Review.scheduled_for.asc()
            )
            .all()
        )

        today = (
            base_query
            .filter(
                Review.status == ReviewStatus.PENDING,
                Review.scheduled_for >= now,
                Review.scheduled_for <= today_limit
            )
            .order_by(
                Review.scheduled_for.asc()
            )
            .all()
        )

        upcoming = (
            base_query
            .filter(
                Review.status == ReviewStatus.PENDING,
                Review.scheduled_for > today_limit
            )
            .order_by(
                Review.scheduled_for.asc()
            )
            .limit(10)
            .all()
        )

        return {

            "overdue": [
                ReviewService.serialize_review(r)
                for r in overdue
            ],

            "today": [
                ReviewService.serialize_review(r)
                for r in today
            ],

            "upcoming": [
                ReviewService.serialize_review(r)
                for r in upcoming
            ]

        }