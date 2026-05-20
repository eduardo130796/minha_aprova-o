from sqlalchemy import Column, Integer, Float, String, JSON, DateTime, func
from app.database.session import Base

class StrategyTelemetry(Base):
    __tablename__ = "strategy_telemetry"
    
    id = Column(Integer, primary_key=True, index=True)
    topic_id = Column(Integer, index=True)
    action_type = Column(String) # recommendation, risk_detected, status_change
    
    # Snapshot of scores at the time of decision
    domain_score = Column(Float)
    retention_score = Column(Float)
    strategic_priority = Column(Float)
    
    # Explanatory metadata
    factors = Column(JSON) # { "decay_weight": 0.4, "error_weight": 0.4, ... }
    reason = Column(String)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
