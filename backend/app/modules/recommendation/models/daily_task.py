from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    Date,
    Float,
    Text,
    func,
    Index,
)

from sqlalchemy.orm import relationship

from app.database.session import Base


class DailyTask(Base):

    __tablename__ = "daily_tasks"

    # =========================================================
    # PRIMARY KEY
    # =========================================================

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    # =========================================================
    # RELATIONSHIPS
    # =========================================================

    snapshot_id = Column(
        Integer,
        ForeignKey(
            "recommendation_snapshots.id",
            ondelete="CASCADE",
        ),
        nullable=True,
        index=True,
    )

    snapshot = relationship(
        "RecommendationSnapshot",
        back_populates="tasks",
        lazy="joined",
    )

    # =========================================================
    # STRATEGIC TASK DATA
    # =========================================================

    task_type = Column(
        String,
        nullable=True,
        index=True,
    )

    priority = Column(
        String,
        nullable=True,
        index=True,
    )

    subject_name = Column(
        String,
        nullable=True,
        index=True,
    )

    topic_name = Column(
        String,
        nullable=True,
    )

    questions = Column(
        Integer,
        nullable=True,
        default=0,
    )

    reason = Column(
        Text,
        nullable=True,
    )

    recommended_mode = Column(
        String,
        nullable=True,
    )

    review_reason = Column(
        Text,
        nullable=True,
    )

    strategic_reason = Column(
        Text,
        nullable=True,
    )

    urgency_level = Column(
        String,
        nullable=True,
        index=True,
    )

    estimated_effort = Column(
        Float,
        nullable=True,
        default=30.0,
    )

    cognitive_load = Column(
        String,
        nullable=True,
        default="medium",
    )

    # =========================================================
    # EXECUTION & VALIDATION
    # =========================================================

    completion_quality = Column(
        Float,
        nullable=True,
    )

    cognitive_drain = Column(
        Float,
        nullable=True,
    )

    perceived_difficulty = Column(
        Float,
        nullable=True,
    )

    actual_duration = Column(
        Integer,
        nullable=True,
    )

    # =========================================================
    # TASK STATUS
    # =========================================================

    completed = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )


    is_skipped = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    is_bonus = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    auto_completed = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True,
        index=True,
    )

    # =========================================================
    # TEMPORAL DATA
    # =========================================================

    task_date = Column(
        Date,
        nullable=False,
        index=True,
    )

    completion_date = Column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )
    topic_id = Column(
        Integer,
        ForeignKey("topics.id"),
        nullable=True,
        index=True,
    )

    # =========================================================
    # TABLE INDEXES
    # =========================================================

    __table_args__ = (

        Index(
            "idx_daily_task_active_date",
            "task_date",
            "is_active",
        ),

        Index(
            "idx_daily_task_priority",
            "priority",
            "urgency_level",
        ),

        Index(
            "idx_daily_task_execution",
            "completed",
            "is_skipped",
        ),
    )