from sqlalchemy import (
    Column,
    Integer,
    Float,
    ForeignKey,
    DateTime,
    func,
    String
)
from enum import Enum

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
        default=100.0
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
        default="não iniciado"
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
        Integer,
        default=0
    )

    review_type = Column(Integer)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    topic = relationship(
        "Topic",
        back_populates="reviews"
    )

class ReviewStatus(str, Enum):

    PENDING = "pending"

    COMPLETED = "completed"

    EXPIRED = "expired"

class ReviewType(str, Enum):

    SHORT = "short"

    MEDIUM = "medium"

    LONG = "long"