import sys
import os
import asyncio
from datetime import datetime, timezone, date

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

# Mock google.genai if missing
try:
    from google import genai
except ImportError:
    from unittest.mock import MagicMock
    mock_google = MagicMock()
    sys.modules["google"] = mock_google
    sys.modules["google.genai"] = mock_google.genai

from app.database.session import SessionLocal
from app.modules.recommendation.services.adaptive_planning import AdaptivePlanningService
from app.modules.recommendation.models.recommendation_snapshot import RecommendationSnapshot
from app.modules.recommendation.models.daily_task import DailyTask

async def audit_consistency():
    print("Executing Final Consistency Audit (Phase 2.4C)...")
    db = SessionLocal()
    try:
        # Force generate a new mission
        print("Regenerating mission...")
        res = await AdaptivePlanningService.generate_daily_plan(db, force=True)
        snap_id = res["snapshot_id"]
        
        # Load snapshot and its tasks
        snapshot = db.query(RecommendationSnapshot).get(snap_id)
        tasks = db.query(DailyTask).filter(DailyTask.snapshot_id == snap_id).all()
        
        focus_data = snapshot.focus or []
        comp = snapshot.ai_insight.get("mission_composition", {})
        
        real_comp = {
            "reviews": 0,
            "carryover": 0,
            "new_topics": 0,
            "practice": 0
        }
        for t in focus_data:
            g = t.get("pedagogical_group")
            if g == "REVIEW": real_comp["reviews"] += 1
            elif g == "CARRYOVER": real_comp["carryover"] += 1
            elif g == "EXPANSION": real_comp["new_topics"] += 1
            elif g == "PRACTICE": real_comp["practice"] += 1
            
        print(f"Snapshot ID: {snap_id}")
        print(f"Stored Composition: {comp}")
        print(f"Real Task Distribution: {real_comp}")
        
        is_consistent = True
        for key in real_comp:
            if comp.get(key) != real_comp[key]:
                print(f"FAILED: {key} mismatch! Stored={comp.get(key)} vs Real={real_comp[key]}")
                is_consistent = False
        
        if is_consistent:
            print("SUCCESS: Snapshot mission_composition is 100% consistent with final tasks.")
        
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(audit_consistency())
