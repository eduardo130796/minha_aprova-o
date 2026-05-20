from sqlalchemy import Column, Integer, String, DateTime, func, Boolean
from app.database.session import Base

class Streak(Base):
    __tablename__ = "streaks"
    
    id = Column(Integer, primary_key=True, index=True)
    current_streak = Column(Integer, default=0)
    longest_streak = Column(Integer, default=0)
    last_study_date = Column(DateTime(timezone=True))
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

class Achievement(Base):
    __tablename__ = "achievements"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(String)
    icon = Column(String)
    is_unlocked = Column(Boolean, default=False)
    unlocked_at = Column(DateTime(timezone=True))
    progress = Column(Integer, default=0)
    goal = Column(Integer, default=100)
