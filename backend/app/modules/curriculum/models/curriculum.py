from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
)

from sqlalchemy.orm import relationship

from app.database.session import Base


class Subject(Base):

    __tablename__ = "subjects"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    name = Column(
        String,
        unique=True,
        nullable=False,
        index=True,
    )

    topics = relationship(
        "Topic",
        back_populates="subject",
        cascade="all, delete-orphan",
    )


class Topic(Base):

    __tablename__ = "topics"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    subject_id = Column(
        Integer,
        ForeignKey(
            "subjects.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    name = Column(
        String,
        nullable=False,
        index=True,
    )

    subject = relationship(
        "Subject",
        back_populates="topics",
    )

    study_sessions = relationship(
        "StudySession",
        back_populates="topic",
    )

    reviews = relationship(
        "Review",
        back_populates="topic",
        cascade="all, delete-orphan",
    )

    progress = relationship(
        "TopicProgress",
        back_populates="topic",
        uselist=False,
    )