import sys
import os

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database.session import SessionLocal
from app.modules.progress_engine.services.progress_service import ProgressEngineService

def recalculate_all():
    db = SessionLocal()
    try:
        print("Starting full recalculation of TopicProgress records...")
        ProgressEngineService.refresh_all_retention(db)
        print("Recalculation completed successfully.")
    except Exception as e:
        print(f"Error during recalculation: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    recalculate_all()
