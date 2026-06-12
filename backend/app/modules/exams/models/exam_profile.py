from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    Float,
    Boolean,
    ForeignKey,
    UniqueConstraint,
    Index,
    func,
)

from sqlalchemy.orm import relationship

from app.database.session import Base


# =========================================================
# EXAM PROFILE
# =========================================================

class ExamProfile(Base):

    __tablename__ = "exam_profiles"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    name = Column(
        String(255),
        nullable=False,
        index=True,
    )

    banca = Column(
        String(120),
        nullable=True,
        index=True,
    )

    exam_date = Column(
        Date,
        nullable=True,
        index=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    # =====================================================
    # RELATIONSHIPS
    # =====================================================

    roles = relationship(
        "ExamRole",
        back_populates="exam",
        cascade="all, delete-orphan",
    )


# =========================================================
# EXAM ROLE
# =========================================================

class ExamRole(Base):

    __tablename__ = "exam_roles"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    exam_id = Column(
        Integer,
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
        index=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    # =====================================================
    # RELATIONSHIPS
    # =====================================================

    exam = relationship(
        "ExamProfile",
        back_populates="roles",
    )

    groups = relationship(
        "ExamGroup",
        back_populates="role",
        cascade="all, delete-orphan",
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


# =========================================================
# EXAM GROUP
# =========================================================

class ExamGroup(Base):

    __tablename__ = "exam_groups"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    role_id = Column(
        Integer,
        ForeignKey(
            "exam_roles.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    name = Column(
        String(255),
        nullable=False,
    )

    weight = Column(
        Float,
        default=1.0,
    )

    priority_multiplier = Column(
        Float,
        default=1.0,
    )

    question_count = Column(
        Integer,
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    # =====================================================
    # RELATIONSHIPS
    # =====================================================

    role = relationship(
        "ExamRole",
        back_populates="groups",
    )

    subjects = relationship(
        "ExamSubject",
        back_populates="group",
        cascade="all, delete-orphan",
    )


# =========================================================
# EXAM SUBJECT
# =========================================================

class ExamSubject(Base):

    __tablename__ = "exam_subjects"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    role_id = Column(
        Integer,
        ForeignKey(
            "exam_roles.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    group_id = Column(
        Integer,
        ForeignKey(
            "exam_groups.id",
            ondelete="CASCADE",
        ),
        nullable=True,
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

    importance_weight = Column(
        Float,
        nullable=False,
        default=1.0,
    )

    strategic_priority = Column(
        Float,
        nullable=False,
        default=1.0,
    )

    recommended_focus = Column(
        Text,
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    # =====================================================
    # RELATIONSHIPS
    # =====================================================

    role = relationship(
        "ExamRole",
        back_populates="subjects",
    )

    group = relationship(
        "ExamGroup",
        back_populates="subjects",
    )

    subject = relationship(
        "Subject",
    )

    # =====================================================
    # CONSTRAINTS
    # =====================================================

    __table_args__ = (

        UniqueConstraint(
            "role_id",
            "subject_id",
            name="uq_exam_subject_role",
        ),

        Index(
            "idx_exam_subject_priority",
            "role_id",
            "strategic_priority",
        ),
    )


# =========================================================
# EXAM TOPIC
# =========================================================

class ExamTopic(Base):

    __tablename__ = "exam_topics"

    id = Column(
        Integer,
        primary_key=True,
        index=True,
    )

    role_id = Column(
        Integer,
        ForeignKey(
            "exam_roles.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    topic_id = Column(
        Integer,
        ForeignKey(
            "topics.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )

    importance_weight = Column(
        Float,
        nullable=False,
        default=1.0,
    )

    frequency_weight = Column(
        Float,
        nullable=False,
        default=1.0,
    )

    roi_score = Column(
        Float,
        nullable=False,
        default=1.0,
        index=True,
    )

    difficulty_weight = Column(
        Float,
        nullable=False,
        default=1.0,
    )

    board_relevance = Column(
        Float,
        nullable=False,
        default=1.0,
    )

    matching_confidence = Column(
        Float,
        nullable=False,
        default=1.0,
    )

    recommended_mode = Column(
        String(40),
        nullable=True,
        default="mixed",
    )

    review_frequency = Column(
        Integer,
        nullable=False,
        default=7,
    )

    requires_review = Column(
        Boolean,
        nullable=False,
        default=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
    )

    # =====================================================
    # RELATIONSHIPS
    # =====================================================

    role = relationship(
        "ExamRole",
        back_populates="topics",
    )

    topic = relationship(
        "Topic",
    )

    # =====================================================
    # CONSTRAINTS
    # =====================================================

    __table_args__ = (

        UniqueConstraint(
            "role_id",
            "topic_id",
            name="uq_exam_topic_role",
        ),

        Index(
            "idx_exam_topic_roi",
            "role_id",
            "roi_score",
        ),
    )