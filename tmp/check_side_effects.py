import sys
import os

# Add the backend path to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.database.session import SessionLocal
from app.modules.curriculum.models.curriculum import Subject, Topic
from app.modules.exams.models.exam_profile import ExamProfile, ExamRole, ExamSubject, ExamTopic
from app.modules.progress_engine.models.progress import TopicProgress, Review
from app.modules.study.models.study_session import StudySession
from app.modules.planner.services.planner_service import PlannerService
from sqlalchemy import select

def check_side_effects():
    db = SessionLocal()
    try:
        # 1. Get initial state of some priorities
        initial_progress = db.query(TopicProgress).limit(5).all()
        initial_data = {p.id: p.strategic_priority for p in initial_progress}
        
        print("Persistência inicial registrada.")
        
        # 2. Call GET /planner/today (via service)
        print("Executando PlannerService.get_today_mission...")
        PlannerService.get_today_mission(db)
        
        # 3. Check if anything changed
        db.expire_all() # Clear cache to force reload
        final_progress = db.query(TopicProgress).filter(TopicProgress.id.in_(initial_data.keys())).all()
        
        changed = False
        for p in final_progress:
            if p.strategic_priority != initial_data[p.id]:
                print(f"ALERTA: Prioridade do tópico {p.topic_id} mudou de {initial_data[p.id]} para {p.strategic_priority}")
                changed = True
        
        if not changed:
            print("SUCESSO: Nenhuma alteração detectada durante a consulta (GET).")
        else:
            print("FALHA: Side-effects detectados!")

    except Exception as e:
        print(f"Erro: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    check_side_effects()
