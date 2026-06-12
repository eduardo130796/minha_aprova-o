import sys
import os
import asyncio

# Add the backend path to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.database.session import SessionLocal
from app.modules.curriculum.models.curriculum import Subject, Topic
from app.modules.exams.models.exam_profile import ExamProfile, ExamRole, ExamSubject, ExamTopic
from app.modules.progress_engine.models.progress import TopicProgress, Review
from app.modules.study.models.study_session import StudySession
from app.modules.planner.services.planner_service import PlannerService

async def test_planner():
    db = SessionLocal()
    try:
        print("Testando PlannerService.get_today_mission...")
        mission = PlannerService.get_today_mission(db)
        print(f"Sucesso! Tarefas encontradas: {len(mission.get('tasks', []))}")
        
        print("\nTestando PlannerService.get_dashboard_overview...")
        dashboard = PlannerService.get_dashboard_overview(db)
        print(f"Sucesso! Tópicos críticos: {len(dashboard.get('critical_topics', []))}")
        
    except Exception as e:
        print(f"Erro no Planner: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    asyncio.run(test_planner())
