import sys
import os
from datetime import datetime, timedelta, timezone
import random

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.database.session import SessionLocal
from app.modules.curriculum.models.curriculum import Topic, Subject
from app.modules.study.models.study_session import StudySession
from app.modules.progress_engine.services.progress_service import ProgressEngineService
from app.modules.progress_engine.models.progress import TopicProgress

def simulate():
    db = SessionLocal()
    print("Starting User Simulation...")

    # 1. Reset progress for clean simulation
    db.query(TopicProgress).delete()
    db.commit()

    topics = db.query(Topic).all()
    if not topics:
        print("No topics found. Run init_db first.")
        return

    current_time = datetime.now(timezone.utc) - timedelta(days=28)
    
    for day in range(28):
        simulated_date = current_time + timedelta(days=day)
        
        if day in range(7, 14): # Week 2: Hyperfocus on Subject 1
            daily_topics = [t for t in topics if t.subject_id == 1][:5]
        else:
            daily_topics = random.sample(topics, k=random.randint(2, 5))
            
        for topic in daily_topics:
            total = random.randint(10, 30)
            
            if day < 7: accuracy = 0.6
            elif day < 14: accuracy = 0.8
            elif day < 21: accuracy = 0.5 
            else: accuracy = 0.85 
            
            correct = int(total * (accuracy + random.uniform(-0.1, 0.1)))
            correct = max(0, min(total, correct))
            
            session = StudySession(
                topic_id=topic.id,
                total_questions=total,
                correct_answers=correct,
                created_at=simulated_date
            )
            db.add(session)
            db.flush()
            
            ProgressEngineService.process_study_session(db, session)
            
        print(f"Day {day+1}/28 simulated...")
        
    ProgressEngineService.refresh_all_retention(db)
    db.commit()
    db.close()
    print("Simulation Complete!")

if __name__ == "__main__":
    simulate()
