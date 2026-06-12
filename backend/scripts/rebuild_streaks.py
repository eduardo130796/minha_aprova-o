import sys
import os
from datetime import datetime, timezone, timedelta

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database.session import SessionLocal
# Import all models
from app.modules.curriculum.models.curriculum import Subject, Topic 
from app.modules.study.models.study_session import StudySession
from app.modules.progress_engine.models.progress import Review, TopicProgress
from app.modules.gamification.models.gamification import Streak, Achievement
from app.modules.exams.models.exam_profile import ExamProfile, ExamSubject, ExamTopic, ExamRole

def rebuild_streaks():
    db = SessionLocal()
    try:
        print("Starting Historical Streak Reconstruction...")
        
        # 1. Fetch all sessions sorted by date
        sessions = db.query(StudySession).order_by(StudySession.created_at.asc()).all()
        
        if not sessions:
            print("No sessions found to reconstruct.")
            return

        print(f"Processing {len(sessions)} sessions...")
        
        # Identify unique days of study (in UTC)
        study_days = sorted({s.created_at.date() for s in sessions if s.created_at})
        
        current_streak = 0
        longest_streak = 0
        last_date = None
        
        for study_date in study_days:
            if last_date is None:
                current_streak = 1
            elif study_date == last_date + timedelta(days=1):
                current_streak += 1
            elif study_date > last_date + timedelta(days=1):
                current_streak = 1
            # Note: study_date == last_date is impossible due to set()
            
            if current_streak > longest_streak:
                longest_streak = current_streak
            
            last_date = study_date

        # Check if the streak is still alive (last study was today or yesterday)
        today = datetime.now(timezone.utc).date()
        if last_date and last_date < today - timedelta(days=1):
            print(f"Streak expired (last study was {last_date}, today is {today}). Setting current streak to 0.")
            current_streak = 0

        # Update Streak table
        streak_record = db.query(Streak).first()
        old_val = streak_record.current_streak if streak_record else 0
        
        if not streak_record:
            streak_record = Streak(
                current_streak=current_streak,
                longest_streak=longest_streak,
                last_study_date=sessions[-1].created_at
            )
            db.add(streak_record)
        else:
            streak_record.current_streak = current_streak
            streak_record.longest_streak = longest_streak
            streak_record.last_study_date = sessions[-1].created_at

        db.commit()
        print(f"Reconstruction Complete!")
        print(f"  Old Streak: {old_val}")
        print(f"  New Streak: {current_streak}")
        print(f"  Longest Streak: {longest_streak}")
        print(f"  Last Study: {last_date}")

    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    rebuild_streaks()
