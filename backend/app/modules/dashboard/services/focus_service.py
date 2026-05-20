from sqlalchemy.orm import Session
from app.modules.progress_engine.models.progress import TopicProgress
from app.modules.curriculum.models.curriculum import Topic
from app.modules.progress_engine.services.engine_logic import EngineLogic
from sqlalchemy import desc

class FocusService:
    @staticmethod
    def get_daily_focus(db: Session, limit: int = 3):
        priority_topics = db.query(TopicProgress).order_by(desc(TopicProgress.strategic_priority)).limit(limit).all()
        
        focus_items = []
        for tp in priority_topics:
            topic = db.query(Topic).filter(Topic.id == tp.topic_id).first()
            
            # Recalculate factors for explainability (or we could fetch from telemetry, but recalculating is easier here)
            intelligence = EngineLogic.calculate_strategic_priority(
                tp.domain_score,
                tp.retention_score,
                topic.weight if topic else 1.0
            )
            
            focus_items.append({
                "topic_id": topic.id,
                "topic_name": topic.name,
                "subject_name": topic.subject.name,
                "strategic_priority": tp.strategic_priority,
                "factors": intelligence["factors"],
                "action": "Revisar e Praticar" if tp.retention_score < 70 else "Aprofundar Tópico"
            })
            
        return focus_items
