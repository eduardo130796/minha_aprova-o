from sqlalchemy import (
    Column,
    Integer,
    Text,
    Date,
    DateTime,
    func
)

from app.database.session import Base


class ExamProfile(Base):

    __tablename__ = "exam_profiles"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(Text)

    banca = Column(Text)

    exam_date = Column(Date)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )