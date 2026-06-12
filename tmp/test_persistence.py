import sys
import os
import asyncio
from datetime import datetime, date, timezone

# Add the backend path to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from unittest.mock import MagicMock, patch, AsyncMock

# Mock dependencies
sys.modules["app.modules.recommendation.services.gemini_provider"] = MagicMock()
sys.modules["google"] = MagicMock()
sys.modules["google.genai"] = MagicMock()

from app.database.session import SessionLocal
from app.modules.curriculum.models.curriculum import Subject, Topic
from app.modules.exams.models.exam_profile import ExamProfile, ExamRole, ExamSubject, ExamTopic
from app.modules.progress_engine.models.progress import TopicProgress, Review
from app.modules.study.models.study_session import StudySession
from app.modules.planner.services.planner_service import PlannerService
from app.modules.recommendation.models.recommendation_snapshot import RecommendationSnapshot
from app.modules.recommendation.models.daily_task import DailyTask

async def test_persistence_logic():
    print("Testing Daily Mission Persistence Logic...")
    db = SessionLocal()
    
    # 1. Clean up any today's snapshot to start fresh
    db.query(RecommendationSnapshot).filter(
        MagicMock().date(RecommendationSnapshot.generated_at) == date.today()
    ).delete(synchronize_session=False)
    db.commit()

    try:
        # Mocking AdaptivePlanningService.generate_daily_plan
        with patch('app.modules.recommendation.services.adaptive_planning.AdaptivePlanningService.generate_daily_plan', new_callable=AsyncMock) as mock_gen:
            
            # Scenario A: No snapshot exists
            print("Scenario A: Calling get_today_mission when no snapshot exists...")
            
            # We need to simulate that generate_daily_plan creates a snapshot
            def side_effect(db, force=False):
                snap = RecommendationSnapshot(
                    recommendation_type="TEST",
                    generated_at=datetime.now(), # Local time to match date.today()
                    focus=[]
                )
                db.add(snap)
                db.flush()
                return {"success": True}
            
            mock_gen.side_effect = side_effect
            
            mission = await PlannerService.get_today_mission(db)
            
            # Verify it was called
            mock_gen.assert_called_once()
            print("Requirement check: generate_daily_plan was called successfully.")

            # Scenario B: Second call
            print("Scenario B: Calling get_today_mission when snapshot ALREADY exists...")
            mock_gen.reset_mock()
            
            mission2 = await PlannerService.get_today_mission(db)
            
            # Verify it was NOT called again
            mock_gen.assert_not_called()
            print("Requirement check: generate_daily_plan was NOT called again (cached).")
            
            if mission and mission2:
                print("SUCCESS: Persistence logic verified.")

    except Exception as e:
        print(f"Error during test: {e}")
        import traceback
        traceback.print_exc()
    finally:
        # Cleanup
        db.query(RecommendationSnapshot).filter(RecommendationSnapshot.id == 999).delete()
        db.commit()
        db.close()

if __name__ == "__main__":
    asyncio.run(test_persistence_logic())
