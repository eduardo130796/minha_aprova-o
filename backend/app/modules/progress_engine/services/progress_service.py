from datetime import (
    datetime,
    timedelta,
    timezone,
)

import math

from sqlalchemy.orm import Session

from app.modules.curriculum.models.curriculum import (
    Topic,
)

from app.modules.study.models.study_session import (
    StudySession,
)

from app.modules.gamification.services.gamification_service import (
    GamificationService,
)

from app.modules.progress_engine.models.telemetry import (
    StrategyTelemetry,
)

from app.modules.progress_engine.models.progress import (
    Review,
    TopicProgress,
    ReviewType,
    ReviewStatus,
)

from app.modules.progress_engine.services.engine_logic import EngineLogic


class ProgressEngineService:

    # =========================================================
    # DATETIME
    # =========================================================

    @staticmethod
    def utc_now():

        return datetime.now(
            timezone.utc
        )

    # =========================================================
    # INITIALIZE PROGRESS
    # =========================================================

    @staticmethod
    def initialize_progress(
        db: Session,
        topic_id: int,
    ):

        progress = (

            db.query(
                TopicProgress
            )

            .filter(
                TopicProgress.topic_id
                == topic_id
            )

            .first()
        )

        if progress:
            return progress

        progress = TopicProgress(

            topic_id=topic_id,

            total_questions=0,

            total_correct=0,

            study_count=0,

            review_count=0,

            domain_score=0,

            retention_score=0,

            mastery_score=0,

            backlog_score=0,

            strategic_priority=0,

            status=EngineLogic.NEW,

            last_studied_at=None,

            next_review_at=None,
        )

        db.add(progress)

        db.flush()

        return progress

    # =========================================================
    # ACCURACY
    # =========================================================

    @staticmethod
    def calculate_accuracy(
        total_correct: int,
        total_questions: int,
    ) -> float:

        if total_questions <= 0:
            return 0

        return round(

            (
                total_correct
                /
                total_questions
            ) * 100,

            1,
        )

    # =========================================================
    # STABILITY
    # =========================================================

    @staticmethod
    def calculate_stability(
        progress: TopicProgress,
    ) -> float:

        return EngineLogic.calculate_stability(
            mastery_score=progress.mastery_score or 0,
            total_questions=progress.total_questions or 0,
            review_count=progress.review_count or 0,
        )

    # =========================================================
    # RETENTION
    # =========================================================

    @staticmethod
    def calculate_retention(
        progress: TopicProgress,
    ) -> float:

        return EngineLogic.calculate_retention(
            last_studied_at=progress.last_studied_at,
            mastery_score=progress.mastery_score or 0,
            total_questions=progress.total_questions or 0,
            review_count=progress.review_count or 0,
        )

    # =========================================================
    # MASTERY
    # =========================================================

    @staticmethod
    def calculate_mastery(
        progress: TopicProgress,
    ) -> float:

        return EngineLogic.calculate_mastery(
            accuracy_score=progress.domain_score or 0,
            retention_score=progress.retention_score or 0,
            total_questions=progress.total_questions or 0,
            study_count=progress.study_count or 0,
            review_count=progress.review_count or 0,
        )

    # =========================================================
    # BACKLOG
    # =========================================================

    @staticmethod
    def calculate_backlog(
        progress: TopicProgress,
    ) -> float:

        return EngineLogic.calculate_backlog(
            next_review_at=progress.next_review_at
        )

    # =========================================================
    # STATUS
    # =========================================================

    @staticmethod
    def determine_status(
        progress: TopicProgress,
    ):

        return EngineLogic.determine_status(
            mastery_score=progress.mastery_score or 0,
            retention_score=progress.retention_score or 0,
            total_questions=progress.total_questions or 0,
            study_count=progress.study_count or 0,
            next_review_at=progress.next_review_at,
        )

    # =========================================================
    # REVIEW INTERVALS
    # =========================================================

    @staticmethod
    def calculate_review_interval(
        progress: TopicProgress,
        review_type: ReviewStatus,
    ) -> timedelta:

        days = EngineLogic.calculate_review_interval(
            mastery_score=progress.mastery_score or 0,
            retention_score=progress.retention_score or 0,
            review_count=progress.review_count or 0,
            review_type=str(review_type).split(".")[-1],
        )

        return timedelta(days=days)

    # =========================================================
    # PROCESS SESSION
    # =========================================================

    @staticmethod
    def process_study_session(
        db: Session,
        session_data: StudySession,
    ):

        progress = (

            ProgressEngineService
            .initialize_progress(
                db,
                session_data.topic_id,
            )
        )

        previous_mastery = (
            progress.mastery_score
            or 0
        )

        previous_status = (
            progress.status
            or "NEW"
        )

        # =====================================================
        # UPDATE RAW METRICS
        # =====================================================

        progress.total_questions = (

            (
                progress.total_questions
                or 0
            )

            +

            (
                session_data.total_questions
                or 0
            )
        )

        progress.total_correct = (

            (
                progress.total_correct
                or 0
            )

            +

            (
                session_data.correct_answers
                or 0
            )
        )

        progress.study_count = (

            (
                progress.study_count
                or 0
            )
            + 1
        )

        progress.last_studied_at = (

            session_data.created_at

            or

            ProgressEngineService
            .utc_now()
        )

        # =====================================================
        # DOMAIN SCORE
        # =====================================================

        progress.domain_score = (

            ProgressEngineService
            .calculate_accuracy(

                progress.total_correct,

                progress.total_questions,
            )
        )

        # =====================================================
        # RETENTION
        # =====================================================

        progress.retention_score = (

            ProgressEngineService
            .calculate_retention(
                progress
            )
        )

        # =====================================================
        # MASTERY
        # =====================================================

        progress.mastery_score = (

            ProgressEngineService
            .calculate_mastery(
                progress
            )
        )

        # =====================================================
        # BACKLOG
        # =====================================================

        progress.backlog_score = (

            ProgressEngineService
            .calculate_backlog(
                progress
            )
        )

        # =====================================================
        # STATUS
        # =====================================================

        progress.status = (
            ProgressEngineService
            .determine_status(
                progress
            )
        )

        # =====================================================
        # STRATEGIC PRIORITY
        # =====================================================

        priority_data = EngineLogic.calculate_strategic_priority(
            domain_score=progress.domain_score,
            retention_score=progress.retention_score,
            mastery_score=progress.mastery_score,
            backlog_score=progress.backlog_score,
            status=progress.status,
            last_studied_at=progress.last_studied_at,
            topic_weight=1.0 # Default weight
        )
        progress.strategic_priority = priority_data.get("score", 0)

        # =====================================================
        # SCHEDULE REVIEWS
        # =====================================================

        ProgressEngineService.schedule_reviews(
            db=db,
            topic_id=session_data.topic_id,
        )

        # =====================================================
        # TELEMETRY
        # =====================================================

        mastery_delta = abs(

            previous_mastery
            -
            progress.mastery_score
        )

        if (
            mastery_delta >= 5
            or
            previous_status
            !=
            progress.status
        ):

            telemetry = StrategyTelemetry(

                topic_id=
                    progress.topic_id,

                action_type=
                    "progress_update",

                domain_score=
                    progress.domain_score,

                retention_score=
                    progress.retention_score,

                strategic_priority=
                    progress.strategic_priority,

                factors={

                    "mastery":
                        progress.mastery_score,

                    "backlog":
                        progress.backlog_score,

                    "reviews":
                        progress.review_count,
                },

                reason=
                    "Study session processed",

                created_at=
                    ProgressEngineService
                    .utc_now(),
            )

            db.add(telemetry)

        # =====================================================
        # GAMIFICATION
        # =====================================================

        try:

            GamificationService.update_streak(
                db
            )

        except Exception as e:

            print(
                "[ProgressEngine] "
                f"Gamification error: {str(e)}"
            )

        db.commit()

        db.refresh(progress)

        return progress

    # =========================================================
    # REVIEW SCHEDULING
    # =========================================================

    @staticmethod
    def schedule_reviews(
        db: Session,
        topic_id: int,
    ):

        progress = (

            db.query(
                TopicProgress
            )

            .filter(
                TopicProgress.topic_id
                == topic_id
            )

            .first()
        )

        if not progress:
            return

        now = (
            ProgressEngineService
            .utc_now()
        )

        pending_reviews = (
            db.query(Review)
            .filter(
                Review.topic_id == topic_id,
                Review.status == ReviewStatus.PENDING,
            )
            .all()
        )

        existing_types = {r.review_type for r in pending_reviews}
        review_chain = [
            ReviewType.SHORT,
            ReviewType.MEDIUM,
            ReviewType.LONG,
        ]

        any_new = False
        for review_type in review_chain:
            # Task 1: Rule - max 1 pending review per type per topic
            if review_type not in existing_types:
                interval = (
                    ProgressEngineService
                    .calculate_review_interval(
                        progress,
                        review_type,
                    )
                )

                review = Review(
                    topic_id=topic_id,
                    review_type=review_type,
                    status=ReviewStatus.PENDING,
                    scheduled_for=(now + interval),
                )
                db.add(review)
                any_new = True

        if any_new:
            db.flush()

        # Update next_review_at with the earliest of ALL pending reviews
        next_review = (
            db.query(Review)
            .filter(
                Review.topic_id == topic_id,
                Review.status == ReviewStatus.PENDING,
            )
            .order_by(Review.scheduled_for.asc())
            .first()
        )

        if next_review:
            progress.next_review_at = next_review.scheduled_for
        else:
            progress.next_review_at = None

    # =========================================================
    # COMPLETE REVIEW
    # =========================================================

    @staticmethod
    def complete_review(
        db: Session,
        review_id: int,
    ):

        review = (

            db.query(
                Review
            )

            .filter(
                Review.id
                == review_id
            )

            .first()
        )

        if not review:

            return {

                "success": False,

                "message":
                    "Review not found",
            }

        if (
            review.status
            ==
            ReviewStatus.COMPLETED
        ):

            return {

                "success": False,

                "message":
                    "Review already completed",
            }

        review.status = (
            ReviewStatus.COMPLETED
        )

        progress = (

            db.query(
                TopicProgress
            )

            .filter(
                TopicProgress.topic_id
                == review.topic_id
            )

            .first()
        )

        if not progress:

            db.commit()

            return {
                "success": True
            }

        progress.review_count = (

            (
                progress.review_count
                or 0
            )
            + 1
        )

        progress.last_studied_at = (
            ProgressEngineService
            .utc_now()
        )

        # =====================================================
        # RETENTION BOOST
        # =====================================================

        progress.retention_score = min(

            (
                progress.retention_score
                or 0
            ) + 12,

            100,
        )

        # =====================================================
        # RECALCULATE
        # =====================================================

        progress.mastery_score = (

            ProgressEngineService
            .calculate_mastery(
                progress
            )
        )

        progress.backlog_score = (

            ProgressEngineService
            .calculate_backlog(
                progress
            )
        )

        progress.status = (

            ProgressEngineService
            .determine_status(
                progress
            )
        )

        # =====================================================
        # NEXT REVIEW
        # =====================================================

        next_pending = (

            db.query(
                Review
            )

            .filter(

                Review.topic_id
                == review.topic_id,

                Review.status
                ==
                ReviewStatus.PENDING,
            )

            .order_by(
                Review.scheduled_for.asc()
            )

            .first()
        )

        if next_pending:

            progress.next_review_at = (
                next_pending
                .scheduled_for
            )

        else:

            progress.next_review_at = None

        db.commit()

        return {

            "success": True,

            "review_id":
                review.id,

            "topic_id":
                review.topic_id,
        }

    # =========================================================
    # RETENTION REFRESH
    # =========================================================

    @staticmethod
    def refresh_all_retention(
        db: Session,
    ):

        progresses = (
            db.query(
                TopicProgress
            )
            .all()
        )

        for progress in progresses:
            # 1. Recalculate Retention
            progress.retention_score = (
                ProgressEngineService
                .calculate_retention(
                    progress
                )
            )

            # 2. Recalculate Mastery (now uses new logarithmic bonus)
            progress.mastery_score = (
                ProgressEngineService
                .calculate_mastery(
                    progress
                )
            )

            # 3. Recalculate Backlog
            progress.backlog_score = (
                ProgressEngineService
                .calculate_backlog(
                    progress
                )
            )

            # 4. Determine New Status
            progress.status = (
                ProgressEngineService
                .determine_status(
                    progress
                )
            )

            # 5. Update Strategic Priority
            priority_data = EngineLogic.calculate_strategic_priority(
                domain_score=progress.domain_score or 0,
                retention_score=progress.retention_score or 0,
                mastery_score=progress.mastery_score or 0,
                backlog_score=progress.backlog_score or 0,
                status=progress.status,
                last_studied_at=progress.last_studied_at,
                topic_weight=1.0
            )
            progress.strategic_priority = priority_data.get("score", 0)

        db.commit()