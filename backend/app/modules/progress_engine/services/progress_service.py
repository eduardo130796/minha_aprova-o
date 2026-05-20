from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.modules.curriculum.models.curriculum import Topic
from app.modules.gamification.services.gamification_service import (
    GamificationService,
)

from app.modules.progress_engine.models.telemetry import (
    StrategyTelemetry,
)
from app.modules.progress_engine.services.engine_logic import (
    EngineLogic,
)
from app.modules.study.models.study_session import (
    StudySession,
)
from app.modules.progress_engine.models.progress import (
    Review,
    TopicProgress,
    ReviewType,
    ReviewStatus
)


class ProgressEngineService:

    @staticmethod
    def process_study_session(
        db: Session,
        session_data: StudySession
    ):
        
        

        topic = (
            db.query(Topic)
            .filter(
                Topic.id == session_data.topic_id
            )
            .first()
        )

        progress = (
            db.query(TopicProgress)
            .filter(
                TopicProgress.topic_id ==
                session_data.topic_id
            )
            .first()
        )

        previous_priority = (
            progress.strategic_priority
            if progress else 0
        )

        previous_status = (
            progress.status
            if progress else "NEW"
        )


        if not progress:

            progress = TopicProgress(
                topic_id=session_data.topic_id,
                total_questions=0,
                total_correct=0,
                domain_score=0.0,
                retention_score=0.0,
                mastery_score=0.0,
                strategic_priority=0.0,
                error_trend=0.0,
                velocity=0.0,
                backlog_score=0.0,
                study_count=0,
                status="NEW",
            )

            db.add(progress)
            db.flush()

        # =========================
        # UPDATE RAW METRICS
        # =========================

        progress.total_questions = (
            progress.total_questions or 0
        ) + session_data.total_questions

        progress.total_correct = (
            progress.total_correct or 0
        ) + session_data.correct_answers

        progress.study_count = (
            progress.study_count or 0
        ) + 1

        progress.last_studied_at = (
            session_data.created_at
            or datetime.now(timezone.utc)
        )

        progress.backlog_score = max(
            (progress.backlog_score or 0) - 0.3,
            0
        )

        progress.backlog_score = min(
            progress.backlog_score,
            10
        )

        # =========================
        # DOMAIN SCORE
        # =========================

        if progress.total_questions > 0:

            progress.domain_score = round(
                (
                    progress.total_correct /
                    progress.total_questions
                ) * 100,
                1
            )

        else:

            progress.domain_score = 0.0

        # =========================
        # RETENTION
        # =========================

        progress.retention_score = (
            EngineLogic.calculate_retention(
                progress.last_studied_at,
                progress.domain_score,
                progress.total_questions
            )
        )

        # =========================
        # MASTERY SCORE
        # =========================

        progress.mastery_score = round(
            EngineLogic.calculate_mastery(
                progress.domain_score,
                progress.retention_score,
                progress.total_questions
            ),
            1
        )

        # =========================
        # PEDAGOGICAL STATUS
        # =========================

        progress.status = (
            ProgressEngineService
            .determine_status(progress)
        )

        # =========================
        # STRATEGIC PRIORITY
        # =========================
        
        intelligence = (
            EngineLogic
            .calculate_strategic_priority(
                progress.domain_score,
                progress.retention_score,
                progress.mastery_score,
                progress.backlog_score,
                topic.weight if topic else 1.0
            )
        )

        progress.strategic_priority = round(
            intelligence["score"],
            1
        )


        # =========================
        # TELEMETRY
        # =========================

        if ProgressEngineService.should_create_telemetry(

            previous_priority,
            progress.strategic_priority,

            previous_status,
            progress.status

        ):

            telemetry = StrategyTelemetry(
                topic_id=session_data.topic_id,
                action_type="study_session_update",
                domain_score=progress.domain_score,
                retention_score=progress.retention_score,
                strategic_priority=progress.strategic_priority,
                factors=intelligence.get(
                    "factors",
                    {}
                ),
                reason="Update after study session",
                created_at=datetime.now(timezone.utc)
            )

            db.add(telemetry)

        # =========================
        # REVIEWS
        # =========================

        ProgressEngineService.schedule_reviews(
            db=db,
            topic_id=session_data.topic_id
        )

        # =========================
        # GAMIFICATION
        # =========================

        GamificationService.update_streak(db)

        db.commit()

        db.refresh(progress)

        return progress

    @staticmethod
    def determine_status(
        progress
    ):

        total_questions = (
            progress.total_questions or 0
        )

        domain_score = (
            progress.domain_score or 0
        )

        retention = (
            progress.retention_score or 0
        )

        # =========================
        # NEW
        # =========================

        if total_questions <= 0:
            return "NEW"

        # =========================
        # OVERDUE
        # =========================

        if (
            progress.next_review_at
            and
            progress.next_review_at <
            datetime.now(timezone.utc)
        ):
            return "OVERDUE"

        # =========================
        # MASTERED
        # =========================

        if (
            domain_score >= 75
            and
            retention >= 70
            and
            total_questions >= 40
        ):
            return "MASTERED"

        # =========================
        # LEARNING
        # =========================

        return "LEARNING"
    
    @staticmethod
    def get_review_intervals(
        mastery_score: float
    ):

        if mastery_score < 40:

            return {

                ReviewType.SHORT:
                    timedelta(days=1),

                ReviewType.MEDIUM:
                    timedelta(days=3),

                ReviewType.LONG:
                    timedelta(days=7),

            }

        elif mastery_score < 70:

            return {

                ReviewType.SHORT:
                    timedelta(days=3),

                ReviewType.MEDIUM:
                    timedelta(days=10),

                ReviewType.LONG:
                    timedelta(days=30),

            }

        return {

            ReviewType.SHORT:
                timedelta(days=7),

            ReviewType.MEDIUM:
                timedelta(days=30),

            ReviewType.LONG:
                timedelta(days=90),

        }
    

    @staticmethod
    def schedule_reviews(
        db: Session,
        topic_id: int
    ):
        
        expired_reviews = (

            db.query(Review)

            .filter(

                Review.topic_id == topic_id,

                Review.status == ReviewStatus.PENDING,

                Review.scheduled_for <
                datetime.now(timezone.utc)

            )

            .all()

        )

        for review in expired_reviews:

            review.status = ReviewStatus.EXPIRED

        now = datetime.now(timezone.utc)
        progress = (
            db.query(TopicProgress)
            .filter(
                TopicProgress.topic_id == topic_id
            )
            .first()
        )
        if not progress:
            return
        intervals_map = (
            ProgressEngineService
            .get_review_intervals(
                progress.mastery_score
            )
        )

        intervals = list(
            intervals_map.items()
        )

           

        short_interval = intervals_map[
            ReviewType.SHORT
        ]

        exists = (

            db.query(Review)

            .filter(

                Review.topic_id == topic_id,

                Review.review_type ==ReviewType.SHORT,

               Review.status == ReviewStatus.PENDING

            )

            .first()

        )

        if not exists:

            scheduled_for = (
                now + short_interval
            )

            new_review = Review(

                topic_id=topic_id,

                scheduled_for=scheduled_for,

                review_type=ReviewType.SHORT,

                status=ReviewStatus.PENDING

            )

            db.add(new_review)

            db.flush()

            progress.next_review_at = (
                scheduled_for
            )


            progress.updated_at = (
                datetime.now(timezone.utc)
            )

        next_pending = (

            db.query(Review)

            .filter(

                Review.topic_id == topic_id,

                Review.status == ReviewStatus.PENDING

            )

            .order_by(
                Review.scheduled_for.asc()
            )

            .first()

        )

        if next_pending:

            progress.next_review_at = (
                next_pending.scheduled_for
            )

        else:

            progress.next_review_at = None

    @staticmethod
    def refresh_all_retention(
        db: Session
    ):

        batch_size = 500

        offset = 0

        while True:

            progresses = (

                db.query(TopicProgress)

                .offset(offset)

                .limit(batch_size)

                .all()

            )

            if not progresses:
                break

            for progress in progresses:

                topic = (
                    db.query(Topic)
                    .filter(
                        Topic.id ==
                        progress.topic_id
                    )
                    .first()
                )

                progress.retention_score = (
                    EngineLogic.calculate_retention(
                        progress.last_studied_at,
                        progress.domain_score,
                        progress.total_questions
                    )
                )

                progress.mastery_score = round(
                    EngineLogic.calculate_mastery(
                        progress.domain_score,
                        progress.retention_score,
                        progress.total_questions
                    ),
                    1
                )

                progress.status = (
                    ProgressEngineService
                    .determine_status(progress)
                )

                intelligence = (
                    EngineLogic
                    .calculate_strategic_priority(
                        progress.domain_score,
                        progress.retention_score,
                        progress.mastery_score,
                        progress.backlog_score,
                        topic.weight if topic else 1.0
                    )
                )

                progress.strategic_priority = round(
                    intelligence["score"],
                    1
                )

            db.commit()

            offset += batch_size

    @staticmethod
    def should_create_telemetry(
        previous_priority: float,
        new_priority: float,
        previous_status: str,
        new_status: str
    ):

        priority_changed = (
            abs(
                previous_priority -
                new_priority
            ) >= 5
        )

        status_changed = (
            previous_status != new_status
        )

        return (
            priority_changed
            or
            status_changed
        )


    @staticmethod
    def complete_review(
        db: Session,
        review_id: int
    ):
        
    
        review = (
            db.query(Review)
            .filter(
                Review.id == review_id
            )
            .first()
        )

        if not review:

            return {

                "success": False,

                "message":
                    "Review not found"

            }

        if review.status == ReviewStatus.COMPLETED:

            return {

                "success": False,

                "message":
                    "Review already completed"

            }

        review.status = ReviewStatus.COMPLETED

        progress = (
            db.query(TopicProgress)
            .filter(
                TopicProgress.topic_id ==
                review.topic_id
            )
            .first()
        )

        previous_priority = (
            progress.strategic_priority
            if progress else 0
        )

        previous_status = (
            progress.status
            if progress else "NEW"
        )

        if progress:

            # =====================
            # RETENTION BOOST
            # =====================

            progress.last_studied_at = (
                datetime.now(timezone.utc)
            )

            progress.retention_score = (
                EngineLogic.calculate_retention(
                    progress.last_studied_at,
                    progress.domain_score,
                    progress.total_questions
                )
            )
            progress.backlog_score = max(
                (progress.backlog_score or 0) - 0.3,
                0
            )

            progress.backlog_score = min(
                progress.backlog_score,
                10
            )

            # =====================
            # MASTERY
            # =====================

            progress.mastery_score = round(
                EngineLogic.calculate_mastery(
                    progress.domain_score,
                    progress.retention_score,
                    progress.total_questions
                ),
                1
            )

            progress.status = (
                ProgressEngineService
                .determine_status(progress)
            )
            # =====================
            # PRIORITY
            # =====================

            topic = (
                db.query(Topic)
                .filter(Topic.id == progress.topic_id)
                .first()
            )

            intelligence = (
                EngineLogic
                .calculate_strategic_priority(
                    progress.domain_score,
                    progress.retention_score,
                    progress.mastery_score,
                    progress.backlog_score,
                    topic.weight if topic else 1.0
                )
            )

            progress.strategic_priority = round(
                intelligence["score"],
                1
            )
            
            # =====================
            # NEXT REVIEW
            # =====================

            next_interval = (
                ProgressEngineService
                .get_review_intervals(
                    progress.mastery_score
                )
            )

            review_flow = {

                ReviewType.SHORT:
                    ReviewType.MEDIUM,

                ReviewType.MEDIUM:
                    ReviewType.LONG,

                ReviewType.LONG:
                    None

            }

            next_review_type = (
                review_flow.get(
                    review.review_type
                )
            )

            # =====================
            # REVIEW CHAIN ENDED
            # =====================

            if not next_review_type:

                next_pending = (

                    db.query(Review)

                    .filter(

                        Review.topic_id ==
                        review.topic_id,

                        Review.status ==
                        ReviewStatus.PENDING

                    )

                    .order_by(
                        Review.scheduled_for.asc()
                    )

                    .first()

                )

                progress.next_review_at = (
                    next_pending.scheduled_for
                    if next_pending
                    else None
                )

                db.commit()

                return {

                    "success": True,

                    "message":
                        "Review chain completed"

                }

            # =====================
            # NEXT REVIEW INTERVAL
            # =====================

            next_interval = (
                ProgressEngineService
                .get_review_intervals(
                    progress.mastery_score
                )
            )

            next_review_exists = (

                db.query(Review)

                .filter(

                    Review.topic_id ==
                    review.topic_id,

                    Review.review_type ==
                    next_review_type,

                    Review.status ==
                    ReviewStatus.PENDING

                )

                .first()

            )

            if not next_review_exists:

                next_review = Review(

                    topic_id=
                        review.topic_id,

                    review_type=
                        next_review_type,

                    status=
                        ReviewStatus.PENDING,

                    scheduled_for=(

                        datetime.now(
                            timezone.utc
                        )

                        +

                        next_interval[
                            next_review_type
                        ]

                    )

                )

                db.add(next_review)
            
            next_pending = (

                db.query(Review)

                .filter(

                    Review.topic_id ==
                    review.topic_id,

                    Review.status == ReviewStatus.PENDING

                )

                .order_by(
                    Review.scheduled_for.asc()
                )

                .first()

            )

            if next_pending:

                progress.next_review_at = (
                    next_pending.scheduled_for
                )

            else:

                progress.next_review_at = None

            progress.updated_at = (
                    datetime.now(timezone.utc)
                )
            
            if ProgressEngineService.should_create_telemetry(

                previous_priority,
                progress.strategic_priority,

                previous_status,
                progress.status

            ):
                
                telemetry = StrategyTelemetry(

                    topic_id=progress.topic_id,

                    action_type="review_completed",

                    domain_score=progress.domain_score,

                    retention_score=progress.retention_score,

                    strategic_priority=progress.strategic_priority,

                    factors=intelligence.get(
                        "factors",
                        {}
                    ),

                    reason="Review completed",

                    created_at=datetime.now(
                        timezone.utc
                    )

                )

                db.add(telemetry)

        db.commit()

        return {

            "success": True,

            "review_id":
                review.id,

            "topic_id":
                review.topic_id

        }