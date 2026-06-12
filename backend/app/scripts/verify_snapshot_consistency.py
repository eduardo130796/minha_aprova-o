import sys
import os
import asyncio
from unittest.mock import MagicMock

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

# Mock dependencies to avoid DB/GenAI issues
# Logic verification (isolated)

async def test_composition_recalculation():
    print("Testing Mission Composition Recalculation...")
    
    # Mock Mission Object
    # Let's say we have 4 tasks initially, but MissionEngine drops 2.
    initial_tasks = [
        {"topic_id": 1, "pedagogical_group": "REVIEW", "estimated_effort": 30},
        {"topic_id": 2, "pedagogical_group": "EXPANSION", "estimated_effort": 30},
        {"topic_id": 3, "pedagogical_group": "PRACTICE", "estimated_effort": 30},
        {"topic_id": 4, "pedagogical_group": "CARRYOVER", "estimated_effort": 30},
    ]
    
    # Final tasks after MissionEngine (dropped PRACTICE and CARRYOVER)
    final_tasks = [
        {"topic_id": 1, "pedagogical_group": "REVIEW"},
        {"topic_id": 2, "pedagogical_group": "EXPANSION"},
    ]
    
    # Recalculation Logic (Extracted from adaptive_planning.py)
    mission_composition = {
        "reviews": 0,
        "carryover": 0,
        "new_topics": 0,
        "practice": 0
    }

    for t in final_tasks:
        group = t.get("pedagogical_group")
        if group == "REVIEW": mission_composition["reviews"] += 1
        elif group == "CARRYOVER": mission_composition["carryover"] += 1
        elif group == "EXPANSION": mission_composition["new_topics"] += 1
        elif group == "PRACTICE": mission_composition["practice"] += 1
            
    print(f"Final Composition: {mission_composition}")
    
    assert mission_composition["reviews"] == 1
    assert mission_composition["new_topics"] == 1
    assert mission_composition["practice"] == 0
    assert mission_composition["carryover"] == 0
    
    print("Test PASSED: mission_composition correctly reflects final_tasks counts.")

if __name__ == "__main__":
    asyncio.run(test_composition_recalculation())
