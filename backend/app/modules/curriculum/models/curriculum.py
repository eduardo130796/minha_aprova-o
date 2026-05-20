from sqlalchemy import Column, Integer, String, ForeignKey, Float
from sqlalchemy.orm import relationship

from app.database.session import Base


class Subject(Base):
    __tablename__ = "subjects"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String, unique=True, index=True)

    weight = Column(Float, default=1.0)

    topics = relationship(
        "Topic",
        back_populates="subject",
        cascade="all, delete-orphan"
    )


class Topic(Base):
    __tablename__ = "topics"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String,
        index=True
    )

    weight = Column(
        Float,
        default=1.0
    )

    frequency_weight = Column(
        Float,
        default=1.0
    )

    roi_score = Column(
        Float,
        default=1.0
    )

    difficulty_score = Column(
        Float,
        default=1.0
    )

    subject_id = Column(
        Integer,
        ForeignKey("subjects.id")
    )

    subject = relationship(
        "Subject",
        back_populates="topics"
    )

    study_sessions = relationship(
        "StudySession",
        back_populates="topic",
        cascade="all, delete-orphan"
    )

    reviews = relationship(
        "Review",
        back_populates="topic",
        cascade="all, delete-orphan"
    )

    progress = relationship(
        "TopicProgress",
        back_populates="topic",
        uselist=False
    )