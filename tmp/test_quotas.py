import sys
import os
import asyncio

# Add the backend path to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from unittest.mock import MagicMock, patch
from sqlalchemy.orm import Session
from app.modules.recommendation.services.recommendation_engine import RecommendationEngineV2

def test_balancing_logic():
    print("Testing quota logic for different coverage levels...")
    
    # Mock tasks
    # 10 REVIEW, 10 CARRYOVER, 10 EXPANSION
    tasks = []
    for i in range(10):
        tasks.append({"topic_id": i, "priority_score": 100-i, "pedagogical_group": "REVIEW", "subject_name": "S1"})
        tasks.append({"topic_id": 10+i, "priority_score": 100-i, "pedagogical_group": "CARRYOVER", "subject_name": "S2"})
        tasks.append({"topic_id": 20+i, "priority_score": 100-i, "pedagogical_group": "EXPANSION", "subject_name": "S3"})
    
    strategy = {"mode": "hybrid"}
    limit = 6

    # Test case 1: Low Coverage (< 30%)
    # EXPANSION = 50% (3 tasks), REVIEW = 35% (2 tasks), CARRYOVER = 15% (1 task)
    with patch('app.modules.exams.services.coverage_service.CoverageService.calculate_exam_coverage') as mock_cov:
        mock_cov.return_value = {"total_coverage_pct": 10}
        
        db = MagicMock(spec=Session)
        # Mock active exam and overdue count
        db.query().first.return_value = MagicMock(id=1)
        db.query().filter().count.return_value = 0
        
        result = RecommendationEngineV2.balance_candidate_tasks(tasks, strategy, limit=limit, db=db)
        print(f"Low Coverage (10%): {result['composition']}")
        # Expectation: {'reviews': 2, 'carryover': 1, 'new_topics': 3}

    # Test case 2: High Coverage (>= 70%)
    # EXPANSION = 15% (1 task), REVIEW = 65% (4 tasks), CARRYOVER = 20% (1 task)
    with patch('app.modules.exams.services.coverage_service.CoverageService.calculate_exam_coverage') as mock_cov:
        mock_cov.return_value = {"total_coverage_pct": 80}
        
        db = MagicMock(spec=Session)
        db.query().first.return_value = MagicMock(id=1)
        db.query().filter().count.return_value = 0

        result = RecommendationEngineV2.balance_candidate_tasks(tasks, strategy, limit=limit, db=db)
        print(f"High Coverage (80%): {result['composition']}")
        # Expectation: {'reviews': 4, 'carryover': 1, 'new_topics': 1}

    # Test case 3: Low Coverage + High Overdue (>= 10)
    # REVIEW += 15%, EXPANSION -= 15%
    # EXPANSION = 35% (2 tasks), REVIEW = 50% (3 tasks), CARRYOVER = 15% (1 task)
    with patch('app.modules.exams.services.coverage_service.CoverageService.calculate_exam_coverage') as mock_cov:
        mock_cov.return_value = {"total_coverage_pct": 10}
        
        db = MagicMock(spec=Session)
        db.query().first.return_value = MagicMock(id=1)
        # Mocking count to return 10
        db.query().filter().count.return_value = 15

        result = RecommendationEngineV2.balance_candidate_tasks(tasks, strategy, limit=limit, db=db)
        print(f"Low Coverage (10%) + High Overdue: {result['composition']}")

if __name__ == "__main__":
    test_balancing_logic()
