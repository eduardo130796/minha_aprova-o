
import sys
import os

# Adjust path to import from app
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.modules.recommendation.services.recommendation_engine import RecommendationEngineV2

def simulate_balance(coverage_pct, has_carryover=False, missing_reviews=False):
    print(f"\nSIMULATING: Coverage={coverage_pct}%, Carryover={has_carryover}, MissingReviews={missing_reviews}")
    
    tasks = []
    # Expansion tasks
    for i in range(10):
        tasks.append({
            "topic_id": i,
            "subject_name": f"Subject {i % 3}",
            "pedagogical_group": "EXPANSION",
            "priority_score": 100 - i
        })
        
    # Review tasks
    if not missing_reviews:
        for i in range(10, 20):
            tasks.append({
                "topic_id": i,
                "subject_name": f"Subject {i % 3}",
                "pedagogical_group": "REVIEW",
                "priority_score": 100 - i
            })
            
    # Practice tasks
    for i in range(20, 25):
        tasks.append({
            "topic_id": i,
            "subject_name": f"Subject {i % 3}",
            "pedagogical_group": "PRACTICE",
            "priority_score": 100 - i
        })
        
    # Carryover tasks
    if has_carryover:
        tasks.append({
            "topic_id": 99,
            "subject_name": "Subject 1",
            "pedagogical_group": "CARRYOVER",
            "priority_score": 150
        })

    # Mock DB or pass None and let coverage be passed if needed
    # Since balance_candidate_tasks calculates coverage from DB, we might need to mock get_active_exam
    
    # Let's monkeypatch RecommendationEngineV2.get_active_exam and CoverageService.calculate_exam_coverage
    original_get_active_exam = RecommendationEngineV2.get_active_exam
    class MockExam: id = 1
    RecommendationEngineV2.get_active_exam = lambda db: MockExam()
    
    from app.modules.exams.services.coverage_service import CoverageService
    original_calculate_coverage = CoverageService.calculate_exam_coverage
    CoverageService.calculate_exam_coverage = lambda db, exam_id: {"total_coverage_pct": coverage_pct}
    
    result = RecommendationEngineV2.balance_candidate_tasks(
        tasks=tasks,
        strategy={},
        limit=10, # Should be ignored
        db="mock_db"
    )
    
    # Restore monkeypatch
    RecommendationEngineV2.get_active_exam = original_get_active_exam
    CoverageService.calculate_exam_coverage = original_calculate_coverage
    
    print("Composition Result:", result["composition"])
    print("Tasks Count:", len(result["tasks"]))
    for t in result["tasks"]:
        print(f"  - [{t['pedagogical_group']}] {t['topic_id']} ({t['subject_name']})")

def simulate_review_cap():
    print(f"\nSIMULATING: Review Cap (Many Reviews, Zero others)")
    tasks = []
    for i in range(10):
        tasks.append({
            "topic_id": i,
            "subject_name": f"Subject {i}", # Many subjects to avoid max_per_subject limit
            "pedagogical_group": "REVIEW",
            "priority_score": 100 - i
        })
    
    # Mocking
    original_get_active_exam = RecommendationEngineV2.get_active_exam
    RecommendationEngineV2.get_active_exam = lambda db: type('MockExam', (), {'id': 1})()
    from app.modules.exams.services.coverage_service import CoverageService
    original_calculate_coverage = CoverageService.calculate_exam_coverage
    CoverageService.calculate_exam_coverage = lambda db, exam_id: {"total_coverage_pct": 10} # Case A: Target Rev = 2
    
    result = RecommendationEngineV2.balance_candidate_tasks(tasks, {}, 10, "mock_db")
    
    RecommendationEngineV2.get_active_exam = original_get_active_exam
    CoverageService.calculate_exam_coverage = original_calculate_coverage
    
    print("Composition Result:", result["composition"])
    print("Tasks Count:", len(result["tasks"]))

if __name__ == "__main__":
    # Test cases
    simulate_balance(10) # Case A: 4 EXP, 2 REV
    simulate_balance(50) # Case B: 3 EXP, 2 REV, 1 PRAC
    simulate_balance(80) # Case C: 2 EXP, 3 REV, 1 PRAC
    
    simulate_balance(10, has_carryover=True)
    simulate_balance(50, missing_reviews=True)
    
    simulate_review_cap()
    
