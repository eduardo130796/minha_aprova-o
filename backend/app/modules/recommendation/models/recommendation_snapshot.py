from sqlalchemy import (
    Column,
    Integer,
    JSON,
    DateTime,
    String,
    Boolean,
    Float,
    func,
    Index,
)

from sqlalchemy.orm import relationship

from app.database.session import Base


class RecommendationSnapshot(Base):

    __tablename__ = "recommendation_snapshots"

    # =========================================================
    # PRIMARY KEY
    # =========================================================

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    # =========================================================
    # STRATEGIC OUTPUTS
    # =========================================================

    focus = Column(
        JSON,
        nullable=True,
    )

    secondary = Column(
        JSON,
        nullable=True,
    )

    ai_insight = Column(
        JSON,
        nullable=True,
    )

    recommendation_type = Column(
        String,
        nullable=True,
        index=True,
    )

    # =========================================================
    # AI TELEMETRY
    # =========================================================

    total_tokens = Column(
        Integer,
        nullable=True,
        default=0,
    )

    prompt_tokens = Column(
        Integer,
        nullable=True,
        default=0,
    )

    completion_tokens = Column(
        Integer,
        nullable=True,
        default=0,
    )

    latency_ms = Column(
        Integer,
        nullable=True,
        default=0,
    )

    estimated_cost = Column(
        Float,
        nullable=True,
        default=0.0,
    )

    topic_count = Column(
        Integer,
        nullable=True,
        default=0,
    )

    # =========================================================
    # EXECUTION STATUS
    # =========================================================

    completed = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    # =========================================================
    # DAILY MISSION
    # =========================================================

    daily_goal_tasks = Column(
        Integer,
        nullable=False,
        default=0,
    )

    daily_goal_questions = Column(
        Integer,
        nullable=False,
        default=0,
    )

    daily_goal_minutes = Column(
        Integer,
        nullable=False,
        default=0,
    )

    mission_completed = Column(
        Boolean,
        nullable=False,
        default=False,
        index=True,
    )

    # =========================================================
    # TEMPORAL DATA
    # =========================================================

    # =========================================================
    # TEMPORAL DATA
    # =========================================================

    generated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        index=True,
    )

    # =========================================================
    # RELATIONSHIPS
    # =========================================================

    tasks = relationship(
        "DailyTask",
        back_populates="snapshot",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    # =========================================================
    # INDEXES
    # =========================================================

    __table_args__ = (

        Index(
            "idx_snapshot_generated_type",
            "generated_at",
            "recommendation_type",
        ),

        Index(
            "idx_snapshot_completion",
            "completed",
            "generated_at",
        ),
    )