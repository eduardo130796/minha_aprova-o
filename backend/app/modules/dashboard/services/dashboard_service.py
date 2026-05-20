from sqlalchemy.orm import Session
from app.modules.dashboard.services.focus_service import FocusService
from app.modules.progress_engine.services.risk_engine import RiskEngine
from app.modules.curriculum.models.curriculum import Subject, Topic
from app.modules.progress_engine.models.progress import TopicProgress
from app.modules.gamification.models.gamification import Streak

class DashboardService:
    @staticmethod
    def get_summary(db: Session):
        # 1. Core Metrics
        total_topics = db.query(Topic).count()
        studied_topics = db.query(TopicProgress).filter(TopicProgress.total_questions > 0).count()
        progress_percentage = (studied_topics / total_topics * 100) if total_topics > 0 else 0
        
        streak_data = db.query(Streak).first()
        current_streak = streak_data.current_streak if streak_data else 0
        
        # 2. Focus & Risks
        focus_of_day = FocusService.get_daily_focus(db)
        identified_risks = RiskEngine.identify_risks(db)
        
        # 3. Subject-wise progress (simplified for high performance)
        subjects = db.query(Subject).all()
        subjects_summary = []
        for subject in subjects:
            topic_ids = [t.id for t in subject.topics]
            sub_total = len(topic_ids)
            sub_studied = db.query(TopicProgress).filter(
                TopicProgress.topic_id.in_(topic_ids),
                TopicProgress.total_questions > 0
            ).count()
            
            sub_progress = (sub_studied / sub_total * 100) if sub_total > 0 else 0
            
            subjects_summary.append({
                "name": subject.name,
                "progress": round(sub_progress, 1),
                "topic_count": sub_total,
                "studied_count": sub_studied
            })
            
        return {
            "overall_progress": round(progress_percentage, 1),
            "current_streak": current_streak,
            "focus_of_day": focus_of_day,
            "risks": identified_risks,
            "subjects": subjects_summary
        }
