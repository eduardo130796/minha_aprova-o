import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database.session import SessionLocal
from app.modules.curriculum.models.curriculum import Topic # Resolve relationship
from app.modules.study.models.study_session import StudySession # Resolve relationship
from app.modules.progress_engine.models.progress import TopicProgress

def verify():
    db = SessionLocal()
    try:
        # Check database constants
        distinct_statuses = db.query(TopicProgress.status).distinct().all()
        print(f"Distinct statuses in DB: {[s[0] for s in distinct_statuses]}")
        
        # Check a sample
        sample = db.query(TopicProgress).filter(TopicProgress.total_questions > 0).first()
        if sample:
            print(f"Sample - Mastery: {sample.mastery_score}, Status: {sample.status}")
    finally:
        db.close()

if __name__ == "__main__":
    verify()
