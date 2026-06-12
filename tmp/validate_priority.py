import sys
import os

# Add the backend path to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.database.session import SessionLocal
from app.modules.curriculum.models.curriculum import Topic, Subject
from app.modules.progress_engine.models.progress import TopicProgress
from app.modules.recommendation.services.recommendation_engine import RecommendationEngineV2
from app.modules.exams.models.exam_profile import ExamRole, ExamProfile, ExamTopic
from datetime import datetime, timedelta, timezone

def validate_priority():
    db = SessionLocal()
    try:
        # 1. Setup a controlled topic
        subject = Subject(name="Validacao Prioridade V2")
        db.add(subject)
        db.flush()
        
        topic = Topic(name="Topico Prioridade Unificada V2", subject_id=subject.id)
        db.add(topic)
        db.flush()
        
        # Create progress with specific metrics
        progress = TopicProgress(
            topic_id=topic.id,
            domain_score=50,
            retention_score=60,
            mastery_score=40,
            backlog_score=10,
            status="LEARNING",
            last_studied_at=datetime.now(timezone.utc) - timedelta(days=5) # No recency penalty
        )
        db.add(progress)
        
        # Create a dummy exam profile/role/topic link
        profile = ExamProfile(name="Exame Teste V2", exam_date=datetime.now(timezone.utc) + timedelta(days=30))
        db.add(profile)
        db.flush()
        
        role = ExamRole(name="Cargo Teste V2", exam_id=profile.id)
        db.add(role)
        db.flush()
        
        et = ExamTopic(role_id=role.id, topic_id=topic.id, importance_weight=1.0)
        db.add(et)
        db.flush()
        
        db.commit()
        
        print(f"Topico ID: {topic.id}, Role ID: {role.id}, ExamTopic ID: {et.id}")
        
        # 2. First calculation (via generate_candidate_tasks)
        candidates = RecommendationEngineV2.generate_candidate_tasks(db, role.id)
        
        print(f"Candidados gerados: {len(candidates)}")
        topic_candidate = next((c for c in candidates if c['topic_id'] == topic.id), None)
        
        if not topic_candidate:
            print("Candidato nao encontrado!")
            return

        priority_missao = topic_candidate['priority_score']
        
        # Refresh from DB
        db.refresh(progress)
        priority_banco = progress.strategic_priority
        
        print(f"\nVALIDACAO PRIORIDADE:")
        print(f"Prioridade Missao: {priority_missao}")
        print(f"Prioridade Banco: {priority_banco}")
        
        if abs(priority_missao - priority_banco) < 0.1:
            print("RESULTADO: SUCESSO! Prioridade unificada.")
        else:
            print("RESULTADO: FALHA! Prioridades divergem.")

        # Cleanup
        db.delete(et)
        db.delete(progress)
        db.delete(topic)
        db.delete(role)
        db.delete(profile)
        db.delete(subject)
        db.commit()

    except Exception as e:
        print(f"Erro na validacao: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    validate_priority()
