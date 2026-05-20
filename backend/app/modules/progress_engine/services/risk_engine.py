from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
from app.modules.progress_engine.models.progress import TopicProgress
from app.modules.curriculum.models.curriculum import Topic, Subject

class RiskEngine:
    @staticmethod
    def identify_risks(db: Session):
        risks = []
        
        # 1. Critical Domain Risk
        critical_topics = db.query(TopicProgress).filter(TopicProgress.domain_score < 40, TopicProgress.total_questions > 0).all()
        for tp in critical_topics:
            topic = db.query(Topic).filter(Topic.id == tp.topic_id).first()
            risks.append({
                "type": "critical_domain",
                "severity": "high",
                "target": topic.name,
                "message": f"Domínio crítico em {topic.name} ({tp.domain_score:.0f}%).",
                "recommendation": "Focar em teoria e questões básicas.",
                "details": {
                    "domain": tp.domain_score,
                    "questions": tp.total_questions
                }
            })
            
        # 2. Retention Decay Risk
        decaying_topics = db.query(TopicProgress).filter(TopicProgress.retention_score < 50, TopicProgress.total_questions > 0).all()
        for tp in decaying_topics:
            topic = db.query(Topic).filter(Topic.id == tp.topic_id).first()
            risks.append({
                "type": "retention_decay",
                "severity": "medium",
                "target": topic.name,
                "message": f"Retenção baixa em {topic.name} ({tp.retention_score:.0f}%).",
                "recommendation": "Realizar uma revisão rápida.",
                "details": {
                    "retention": tp.retention_score,
                    "last_studied": tp.last_studied_at.isoformat() if tp.last_studied_at else None
                }
            })
            
        return risks
