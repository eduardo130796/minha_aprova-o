from sqlalchemy import (
    Column,
    Integer,
    JSON,
    DateTime,
    func,
    String,
    Boolean
)

from app.database.session import Base


class RecommendationSnapshot(Base):

    __tablename__ = "recommendation_snapshots"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    focus = Column(JSON)

    secondary = Column(JSON)

    ai_insight = Column(JSON)

    recommendation_type = Column(
        String
    )

    completed = Column(
        Boolean,
        default=False
    )

    generated_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )