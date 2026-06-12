
import sys
import os
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.database.session import SessionLocal
from app.modules.recommendation.models.daily_task import DailyTask
from app.modules.recommendation.models.recommendation_snapshot import RecommendationSnapshot
from app.modules.recommendation.services.recommendation_engine import RecommendationEngineV2
from datetime import date
from sqlalchemy import func

def audit_phase_2_4():
    db = SessionLocal()
    try:
        print("="*60)
        print("AUDIT PHASE 2.4 - REFACTOR VALIDATION")
        print("="*60)

        # 1. AUDITORIA DE CLASSIFICAÇÃO
        print("\n1. CLASSIFICATION AUDIT (Today's Mission)")
        snapshot = db.query(RecommendationSnapshot).filter(
            func.date(RecommendationSnapshot.generated_at) == date.today()
        ).order_by(RecommendationSnapshot.generated_at.desc()).first()

        if not snapshot:
            print("No snapshot found for today. Run generation first.")
        else:
            tasks = db.query(DailyTask).filter(DailyTask.snapshot_id == snapshot.id).all()
            print(f"Snapshot Type: {snapshot.recommendation_type}")
            print(f"{'Topic ID':<10} | {'Topic Name':<30} | {'Group':<12} | {'Score':<8}")
            print("-" * 70)
            for t in tasks:
                # Note: pedagogical_group is not a persistent column in DailyTask 
                # (it might be inferred or we can check the logic)
                # Let's check what's in DailyTask
                print(f"{t.topic_id:<10} | {t.topic_name[:30]:<30} | {t.task_type:<12} | {getattr(t, 'priority', 'N/A'):<8}")

        # 2. AUDIT 3, 4, 5 - SIMULATED REAL CALLS
        # These will validate the actual LOGIC of RecommendationEngineV2.balance_candidate_tasks
        
        def run_simulated_audit_case(name, coverage, tasks):
            print(f"\n--- {name} ---")
            print(f"Coverage: {coverage}%")
            
            # Monkeypatching for real logic assessment
            original_get_active_exam = RecommendationEngineV2.get_active_exam
            RecommendationEngineV2.get_active_exam = lambda db: type('MockExam', (), {'id': 1})()
            from app.modules.exams.services.coverage_service import CoverageService
            original_calculate_coverage = CoverageService.calculate_exam_coverage
            CoverageService.calculate_exam_coverage = lambda db, exam_id: {"total_coverage_pct": coverage}
            
            result = RecommendationEngineV2.balance_candidate_tasks(
                tasks=tasks,
                strategy={},
                db=db
            )
            
            RecommendationEngineV2.get_active_exam = original_get_active_exam
            CoverageService.calculate_exam_coverage = original_calculate_coverage
            
            print("Composition:", result["composition"])
            print(f"Total Selected: {len(result['tasks'])}")
            for t in result["tasks"]:
                 print(f"  [{t.get('pedagogical_group')}] id={t['topic_id']} score={t['priority_score']}")

        # AUDIT 3: REDISTRIBUTION
        # A) Sem revisões
        tasks_no_rev = [{"topic_id": i, "pedagogical_group": "EXPANSION", "priority_score": 100-i, "subject_name": f"S{i}"} for i in range(10)]
        tasks_no_rev += [{"topic_id": i+20, "pedagogical_group": "PRACTICE", "priority_score": 100-i, "subject_name": f"P{i}"} for i in range(10)]
        run_simulated_audit_case("Case 3A: No Reviews Available (Coverage 10%)", 10, tasks_no_rev)
        # B) Sem expansões
        tasks_no_exp = [{"topic_id": i, "pedagogical_group": "REVIEW", "priority_score": 100-i, "subject_name": f"R{i}"} for i in range(10)]
        tasks_no_exp += [{"topic_id": i+20, "pedagogical_group": "PRACTICE", "priority_score": 100-i, "subject_name": f"P{i}"} for i in range(10)]
        run_simulated_audit_case("Case 3B: No Expansion Available (Coverage 50%)", 50, tasks_no_exp)
        # C) Sem práticas
        tasks_no_prac = [{"topic_id": i, "pedagogical_group": "REVIEW", "priority_score": 100-i, "subject_name": f"R{i}"} for i in range(10)]
        tasks_no_prac += [{"topic_id": i+20, "pedagogical_group": "EXPANSION", "priority_score": 100-i, "subject_name": f"E{i}"} for i in range(10)]
        run_simulated_audit_case("Case 3C: No Practice Available (Coverage 50%)", 50, tasks_no_prac)

        # AUDIT 4: REVIEW LIMITATION
        tasks_audit_4 = [{"topic_id": i, "pedagogical_group": "REVIEW", "priority_score": 100-i, "subject_name": f"R{i}"} for i in range(20)]
        tasks_audit_4 += [{"topic_id": i+100, "pedagogical_group": "EXPANSION", "priority_score": 100-i, "subject_name": f"E{i}"} for i in range(10)]
        run_simulated_audit_case("Case 4: Review Limitation (20 REV, 10 EXP, Coverage 10%)", 10, tasks_audit_4)

        # AUDIT 5: CARRYOVER LIMITATION
        tasks_audit_5 = [{"topic_id": i, "pedagogical_group": "CARRYOVER", "priority_score": 100-i, "subject_name": f"C{i}"} for i in range(10)]
        tasks_audit_5 += [{"topic_id": i+100, "pedagogical_group": "EXPANSION", "priority_score": 100-i, "subject_name": f"E{i}"} for i in range(10)]
        tasks_audit_5 += [{"topic_id": i+200, "pedagogical_group": "REVIEW", "priority_score": 100-i, "subject_name": f"R{i}"} for i in range(10)]
        run_simulated_audit_case("Case 5: Carryover Limitation (10 CARRYOVER, Coverage 10%)", 10, tasks_audit_5)

    finally:
        db.close()

if __name__ == "__main__":
    audit_phase_2_4()
