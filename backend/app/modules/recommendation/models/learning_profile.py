from sqlalchemy import Column, Integer, JSON, DateTime, Float, func, ForeignKey
from app.database.session import Base

class LearningProfile(Base):
    __tablename__ = "learning_profiles"

    id = Column(Integer, primary_key=True, index=True)
    

    # Efficiency Indicators (Behavioral Signals)
    # > 1.0 means questions are more efficient than theory
    practice_efficiency = Column(Float, default=1.0)
    
    # Minutes until accuracy/performance drops
    fatigue_threshold = Column(Integer, default=90)
    
    # Preferred hour of study (0-23)
    peak_performance_start = Column(Integer, default=9)
    
    # Logic: { "subject_id": decay_factor } 
    # decay_factor > 1.0 means faster forgetting than normal
    retention_decay_map = Column(JSON, default=dict)
    
    # Minutes of continuous theory tolerated before fatigue
    theory_tolerance = Column(Integer, default=45)
    
    # Speed of topic absorption: topics / hour
    absorption_velocity = Column(Float, default=1.0)

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
