from sqlalchemy import (
    Column,
    Integer,
    Float,
    ForeignKey,
    DateTime,
    func,
    String,
    Enum
)
import enum

from sqlalchemy.orm import relationship

from app.database.session import Base


class TopicProgress(Base):

    __tablename__ = "topic_progress"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    topic_id = Column(
        Integer,
        ForeignKey("topics.id"),
        unique=True
    )

    # =========================
    # CORE DOMAIN
    # =========================

    domain_score = Column(
        Float,
        default=0.0
    )

    retention_score = Column(
        Float,
        default=70.0
    )

    mastery_score = Column(
        Float,
        default=0.0
    )

    # =========================
    # INTELLIGENCE METRICS
    # =========================

    strategic_priority = Column(
        Float,
        default=0.0
    )


    error_trend = Column(
        Float,
        default=0.0
    )

    velocity = Column(
        Float,
        default=0.0
    )

    backlog_score = Column(
        Float,
        default=0.0
    )

    # =========================
    # STATS
    # =========================

    total_questions = Column(
        Integer,
        default=0
    )

    total_correct = Column(
        Integer,
        default=0
    )

    study_count = Column(
        Integer,
        default=0
    )

    # =========================
    # STATUS
    # =========================

    status = Column(
        String(30),
        default="NEW"
    )

    # =========================
    # DATES
    # =========================

    last_studied_at = Column(
        DateTime(timezone=True)
    )

    next_review_at = Column(
        DateTime(timezone=True)
    )

    updated_at = Column(
        DateTime(timezone=True),
        onupdate=func.now()
    )

    # =========================
    # RELATIONSHIPS
    # =========================

    topic = relationship(
        "Topic",
        back_populates="progress"
    )
    review_count = Column(
        Integer,
        nullable=False,
        default=0,
    )
    retention_stage = Column(
        Integer,
        nullable=False,
        default=0,
    )

class ReviewStatus(str, enum.Enum):

    PENDING = "pending"

    COMPLETED = "completed"

    EXPIRED = "expired"

class ReviewType(str, enum.Enum):

    SHORT = "short"

    MEDIUM = "medium"

    LONG = "long"
class Review(Base):

    __tablename__ = "reviews"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    topic_id = Column(
        Integer,
        ForeignKey("topics.id")
    )

    scheduled_for = Column(
        DateTime(timezone=True),
        nullable=False
    )

    status = Column(

        Enum(

            ReviewStatus,

            name="review_status",

            values_callable=lambda obj: [
                e.value for e in obj
            ]
        ),

        nullable=False,

        default=ReviewStatus.PENDING
    )

    review_type = Column(

        Enum(

            ReviewType,

            name="review_type",

            values_callable=lambda obj: [
                e.value for e in obj
            ]
        ),

        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    topic = relationship(
        "Topic",
        back_populates="reviews"
    )

