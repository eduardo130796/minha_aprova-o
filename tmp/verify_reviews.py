import sys
import os

# Add the backend path to sys.path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.database.session import SessionLocal
from app.modules.curriculum.models.curriculum import Subject, Topic
from app.modules.study.services.study_service import StudyService
from app.modules.study.schemas.study_session import StudySessionCreate
from app.modules.progress_engine.models.progress import Review, ReviewType

def verify():
    db = SessionLocal()
    try:
        # 1. Create a dummy subject and topic
        subject = Subject(name="Teste Arquitetura")
        db.add(subject)
        db.flush()
        
        topic = Topic(name="Topico Teste Revisao", subject_id=subject.id)
        db.add(topic)
        db.flush()
        db.commit()
        
        print(f"Topico criado ID: {topic.id}")
        
        # 2. Register a study session
        session_in = StudySessionCreate(
            topic_id=topic.id,
            total_questions=10,
            correct_answers=8,
            study_type="theory",
            duration_minutes=30
        )
        
        StudyService.create_session(db, session_in)
        
        # 3. Check created reviews
        reviews = db.query(Review).filter(Review.topic_id == topic.id).all()
        
        print(f"Total de revisoes criadas: {len(reviews)}")
        for r in reviews:
            print(f" - Tipo: {r.review_type}, Data: {r.scheduled_for}")
            
        # Verify types
        types = [r.review_type for r in reviews]
        expected = [ReviewType.SHORT, ReviewType.MEDIUM, ReviewType.LONG]
        
        all_present = all(t in types for t in expected)
        no_duplicates = len(reviews) == 3
        
        if all_present and no_duplicates:
            print("\nRESULTADO: SUCESSO! 1 SHORT, 1 MEDIUM, 1 LONG criados, sem duplicidade.")
        else:
            print(f"\nRESULTADO: FALHA! Esperado 3 (S/M/L), encontrado {len(reviews)}.")
            
        # Cleanup
        db.delete(topic)
        db.delete(subject)
        db.commit()
        
    except Exception as e:
        print(f"Erro no teste: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    verify()
