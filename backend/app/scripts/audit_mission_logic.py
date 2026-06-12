import sys
import os
import asyncio
from datetime import datetime, timezone, date, timedelta
from typing import List, Dict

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
from app.modules.recommendation.services.recommendation_engine import RecommendationEngineV2
from app.modules.recommendation.services.adaptive_planning import AdaptivePlanningService
from app.modules.recommendation.models.recommendation_snapshot import RecommendationSnapshot
from app.modules.recommendation.models.daily_task import DailyTask
from app.modules.progress_engine.models.progress import TopicProgress
from app.modules.curriculum.models.curriculum import Topic
from app.modules.exams.models.exam_profile import ExamRole

def print_separator(title=""):
    print("\n" + "="*60)
    if title:
        print(f" {title} ".center(60, "="))
        print("="*60)

def audit_real_mission():
    print_separator("1 & 6. AUDITORIA DE CLASSIFICAÇÃO E ORIGEM")
    db = SessionLocal()
    try:
        # Get last snapshot
        snapshot = db.query(RecommendationSnapshot).order_by(RecommendationSnapshot.generated_at.desc()).first()
        if not snapshot:
            print("Nenhum snapshot encontrado para auditoria.")
            return

        print(f"Snapshot ID: {snapshot.id} | Gerado em: {snapshot.generated_at}")
        
        tasks = db.query(DailyTask).filter(DailyTask.snapshot_id == snapshot.id).all()
        
        # Focus data from snapshot might have more categorical info
        focus_data = snapshot.focus or []
        focus_map = {t.get("topic_id"): t for t in focus_data if isinstance(t, dict)}

        print(f"{'TOPIC_ID':<10} | {'TOPIC_NAME':<30} | {'GROUP':<15} | {'ORIGEM':<15} | {'SCORE':<6}")
        print("-" * 85)

        for task in tasks:
            f_data = focus_map.get(task.topic_id, {})
            group = f_data.get("pedagogical_group", "UNKNOWN")
            score = f_data.get("priority_score", 0.0)
            
            # Inferred Origin based on task attributes if not explicitly stored
            # In the real code, origins are injected into candidate_tasks
            # EXPANSION -> total_questions == 0 in generate_candidate_tasks
            # REVIEW_ENGINE -> injected via ReviewEngine.build_pending_review_tasks
            # CARRYOVER_ENGINE -> injected via CarryoverEngine.get_pending_tasks
            
            origin = "PRACTICE"
            if group == "REVIEW": origin = "REVIEW_ENGINE"
            elif group == "CARRYOVER": origin = "CARRYOVER_ENGINE"
            elif group == "EXPANSION": origin = "EXPANSION"

            print(f"{task.topic_id:<10} | {task.topic_name[:30]:<30} | {group:<15} | {origin:<15} | {score:<6}")

    finally:
        db.close()

def audit_snapshot_integrity():
    print_separator("7. AUDITORIA DE SNAPSHOT")
    db = SessionLocal()
    try:
        snapshot = db.query(RecommendationSnapshot).order_by(RecommendationSnapshot.generated_at.desc()).first()
        if not snapshot: return

        tasks = db.query(DailyTask).filter(DailyTask.snapshot_id == snapshot.id).all()
        actual_count = len(tasks)
        
        print(f"Snapshot topic_count (DB): {snapshot.topic_count}")
        print(f"Real DailyTask count: {actual_count}")
        
        if snapshot.topic_count != actual_count:
            print(f"DIVERGÊNCIA: topic_count ({snapshot.topic_count}) != actual ({actual_count})")
        else:
            print("OK: topic_count coincide com o número de tarefas.")

        # Check mission_composition
        ai_insight = snapshot.ai_insight or {}
        comp = ai_insight.get("mission_composition", {})
        
        focus_data = snapshot.focus or []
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

        print(f"Composição em ai_insight: {comp}")
        print(f"Composição real (focus): {real_comp}")

        for key in ["reviews", "carryover", "new_topics", "practice"]:
            if comp.get(key, 0) != real_comp.get(key, 0):
                print(f"DIVERGÊNCIA em {key}: insight={comp.get(key)} vs real={real_comp.get(key)}")

    finally:
        db.close()

def simulate_scenarios():
    print_separator("2, 3, 4, 5. AUDITORIA DE COMPOSIÇÃO E REDISTRIBUIÇÃO")
    
    strategy = {"subjects_per_day": 3, "questions_per_task": 10}
    
    def run_scenario(name, available_tasks, coverage=50):
        print(f"\nCENÁRIO: {name}")
        # Mocking coverage calculation inside balance_candidate_tasks is hard without db
        # but the code uses coverage_pct from db if provided.
        # We can pass a mock DB or just see the logic.
        # Since we want to validate the LOGIC Branch, let's look at the implementation.
        
        # We'll use a trick: balance_candidate_tasks uses coverage_pct < 30 etc.
        # Let's mock the result of balance_candidate_tasks
        
        result = RecommendationEngineV2.balance_candidate_tasks(
            tasks=available_tasks,
            strategy=strategy,
            limit=6
        )
        print(f"TARGETS (Metas baseadas em cobertura): Sugestão mission_composition: {result.get('composition')}")
        print(f"SELECTED: {len(result['tasks'])} tarefas")
        for t in result['tasks']:
            print(f" - {t['topic_name']} ({t['pedagogical_group']})")

    # Mock Task Factory
    def t(name, group, subj="Geral", score=50):
        return {"topic_name": name, "pedagogical_group": group, "priority_score": score, "subject_name": subj, "topic_id": id(name)}

    # Scenario A: No reviews
    tasks_a = [t(f"Exp {i}", "EXPANSION", f"Subj {i}") for i in range(10)] + [t(f"Prac {i}", "PRACTICE", f"Subj {i+20}") for i in range(10)]
    run_scenario("A) Sem revisões disponíveis", tasks_a)

    # Scenario B: No expansions
    tasks_b = [t(f"Rev {i}", "REVIEW", f"Subj {i}") for i in range(10)] + [t(f"Prac {i}", "PRACTICE", f"Subj {i+20}") for i in range(10)]
    run_scenario("B) Sem expansões disponíveis", tasks_b)

    # Scenario C: No practices
    tasks_c = [t(f"Rev {i}", "REVIEW", f"Subj {i}") for i in range(10)] + [t(f"Exp {i}", "EXPANSION", f"Subj {i+20}") for i in range(10)]
    run_scenario("C) Sem práticas disponíveis", tasks_c)

    # Audit 4: Limitation of Review (Limit 2 if coverage < 30)
    # Since we can't easily force coverage_pct in balance_candidate_tasks without DB mock, 
    # we'll just note that the code HAS: if coverage_pct < 30: target_rev = 2.
    # We'll simulate 20 reviews, 10 expansions.
    tasks_limit = [t(f"Rev {i}", "REVIEW") for i in range(20)] + [t(f"Exp {i}", "EXPANSION") for i in range(10)]
    run_scenario("4) Limitação de Review (>20 rev available)", tasks_limit)

    # Audit 5: Carryover limit 1
    tasks_carry = [t(f"Carry {i}", "CARRYOVER") for i in range(10)] + [t(f"Exp {i}", "EXPANSION") for i in range(5)]
    run_scenario("5) Carryover (10 pending)", tasks_carry)

async def audit_persistence():
    print_separator("8. AUDITORIA DE PERSISTÊNCIA DIÁRIA")
    db = SessionLocal()
    try:
        # Simulate Day 1 call 1
        print("Dia 1 - Chamada 1: gerando missão...")
        res1 = await AdaptivePlanningService.generate_daily_plan(db, force=False)
        snap1_id = res1.get("snapshot_id")
        cached1 = res1.get("cached", False)
        print(f"Resultado: snapshot_id={snap1_id}, cached={cached1}")

        # Simulate Day 1 call 2
        print("Dia 1 - Chamada 2: consultando novamente...")
        res2 = await AdaptivePlanningService.generate_daily_plan(db, force=False)
        snap2_id = res2.get("snapshot_id")
        cached2 = res2.get("cached", False)
        print(f"Resultado: snapshot_id={snap2_id}, cached={cached2}")

        if snap1_id == snap2_id and cached2:
            print("OK: Reuso de snapshot no mesmo dia funcionando.")
        else:
            print("FALHA: Snapshot não reutilizado ou cache falhou.")

        # Dia 2 simulation is harder without actually changing system clock.
        # But we can verify the query logic in generate_daily_plan.
        print("\nNota: A verificação de 'Novo Dia' baseia-se na query SQL por date.today().")

    finally:
        db.close()

async def main():
    print("INICIANDO AUDITORIA FASE 2.4B")
    
    audit_real_mission()
    audit_snapshot_integrity()
    simulate_scenarios()
    await audit_persistence()
    
    print_separator("FIM DA AUDITORIA")

if __name__ == "__main__":
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
