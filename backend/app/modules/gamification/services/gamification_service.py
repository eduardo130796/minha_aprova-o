from sqlalchemy.orm import Session
from datetime import datetime, timezone, timedelta
from app.modules.gamification.models.gamification import Streak

class GamificationService:
    @staticmethod
    def update_streak(db: Session):
        streak = db.query(Streak).first()
        now_utc = datetime.now(timezone.utc)
        
        if not streak:
            streak = Streak(current_streak=1, longest_streak=1, last_study_date=now_utc)
            db.add(streak)
            return streak

        # Standardizing comparison in UTC
        today = now_utc.date()
        last_date = streak.last_study_date.date()
        
        if last_date == today:
            return streak
            
        if last_date == today - timedelta(days=1):
            streak.current_streak += 1
        else:
            streak.current_streak = 1
            
        if streak.current_streak > streak.longest_streak:
            streak.longest_streak = streak.current_streak
            
        streak.last_study_date = now_utc
        return streak

    @staticmethod
    def check_achievements(db: Session, total_questions: int, streak_count: int):
        # Initial logic for achievements
        # (Could be expanded to check specific thresholds)
        pass
