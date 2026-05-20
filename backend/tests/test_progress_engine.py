import pytest
from datetime import datetime, timedelta
from app.modules.curriculum.models.curriculum import Subject, Topic
from app.modules.study.models.study_session import StudySession
from app.modules.progress_engine.services.progress_service import ProgressEngineService
from app.modules.progress_engine.models.progress import TopicProgress, Review
from app.modules.gamification.models.gamification import Streak

def test_process_study_session(db):
    # Setup
    subject = Subject(name="Português")
    db.add(subject)
    db.flush()
    topic = Topic(name="Crase", subject_id=subject.id)
    db.add(topic)
    db.flush()
    
    session = StudySession(topic_id=topic.id, total_questions=10, correct_answers=8)
    db.add(session)
    db.flush()
    
    # Execute
    ProgressEngineService.process_study_session(db, session)
    
    # Verify Progress
    progress = db.query(TopicProgress).filter(TopicProgress.topic_id == topic.id).first()
    assert progress is not None
    assert progress.domain_score == 80.0
    assert progress.total_questions == 10
    assert progress.total_correct == 8
    
    # Verify Reviews
    reviews = db.query(Review).filter(Review.topic_id == topic.id).all()
    assert len(reviews) == 3 # 24h, 7d, 30d
    
    # Verify Streak
    streak = db.query(Streak).first()
    assert streak.current_streak == 1

from app.modules.gamification.services.gamification_service import GamificationService

def test_streak_increment(db):
    # Setup initial streak
    yesterday = datetime.now() - timedelta(days=1)
    streak = Streak(current_streak=1, longest_streak=1, last_study_date=yesterday)
    db.add(streak)
    db.commit()
    
    # Execute
    GamificationService.update_streak(db)
    
    # Verify
    updated_streak = db.query(Streak).first()
    assert updated_streak.current_streak == 2
    assert updated_streak.last_study_date.date() == datetime.now().date()
