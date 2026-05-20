from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    Date,
    func
)

from app.database.session import Base


class DailyTask(Base):

    __tablename__ = "daily_tasks"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    snapshot_id = Column(
        Integer,
        ForeignKey(
            "recommendation_snapshots.id"
        )
    )

    task_type = Column(String)

    priority = Column(String)

    subject_name = Column(String)

    topic_name = Column(String)

    questions = Column(Integer)

    reason = Column(String)

    completed = Column(
        Boolean,
        default=False
    )

    skipped = Column(
        Boolean,
        default=False
    )
    auto_completed = Column(
        Boolean,
        default=False
    )
    is_active = Column(
        Boolean,
        default=True
    )

    task_date = Column(
        Date,
        nullable=False
    )

    completion_date = Column(
        DateTime(timezone=True)
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    