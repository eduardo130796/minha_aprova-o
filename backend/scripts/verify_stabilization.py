import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database.session import SessionLocal
from app.modules.progress_engine.models.progress import TopicProgress
from app.modules.curriculum.services.curriculum_service import CurriculumService

def verify():
    db = SessionLocal()
    try:
        # Check database constants
        distinct_statuses = db.query(TopicProgress.status).distinct().all()
        print(f"Distinct statuses in DB: {[s[0] for s in distinct_statuses]}")
        
        # Check API response (mock call to CurriculumService)
        edital = CurriculumService.get_edital_completo(db)
        if edital:
            first_topic = edital[0]['topics'][0] if edital[0]['topics'] else None
            if first_topic:
                print(f"Sample API status for '{first_topic['name']}': {first_topic['status']}")
    finally:
        db.close()

if __name__ == "__main__":
    verify()
