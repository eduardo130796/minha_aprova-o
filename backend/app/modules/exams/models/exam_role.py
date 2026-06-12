from sqlalchemy import (
    Column,
    BigInteger,
    String,
    DateTime,
    ForeignKey,
    func,
)

from sqlalchemy.orm import relationship

from app.database.session import Base


class ExamRole(Base):

    __tablename__ = "exam_roles"

    id = Column(
        BigInteger,
        primary_key=True,
        index=True,
    )

    exam_id = Column(
        BigInteger,
        ForeignKey(
            "exam_profiles.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    name = Column(
        String(255),
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    exam = relationship(
        "ExamProfile",
        back_populates="roles",
    )

    subjects = relationship(
        "ExamSubject",
        back_populates="role",
        cascade="all, delete-orphan",
    )

    topics = relationship(
        "ExamTopic",
        back_populates="role",
        cascade="all, delete-orphan",
    )
    groups = relationship(
        "ExamGroup",
        back_populates="role",
        cascade="all, delete-orphan",
    )