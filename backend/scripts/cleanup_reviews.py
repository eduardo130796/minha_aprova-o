import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.database.session import SessionLocal
# Import all models to satisfy SQLAlchemy relationships
from app.modules.curriculum.models.curriculum import Subject, Topic 
from app.modules.study.models.study_session import StudySession
from app.modules.progress_engine.models.progress import Review, ReviewStatus, TopicProgress
from sqlalchemy import func

def cleanup():
    db = SessionLocal()
    try:
        print("Auditing reviews for duplicates...")
        
        duplicates = (
            db.query(
                Review.topic_id,
                Review.review_type,
                func.count(Review.id).label('count')
            )
            .filter(Review.status == ReviewStatus.PENDING)
            .group_by(Review.topic_id, Review.review_type)
            .having(func.count(Review.id) > 1)
            .all()
        )
        
        if not duplicates:
            print("No duplicate reviews found.")
        else:
            print(f"Found {len(duplicates)} topic-types with duplicates.")
            for topic_id, review_type, count in duplicates:
                print(f"Topic {topic_id}, Type {review_type}: {count} pending reviews. Cleaning up...")
                
                all_pending = (
                    db.query(Review)
                    .filter(
                        Review.topic_id == topic_id,
                        Review.review_type == review_type,
                        Review.status == ReviewStatus.PENDING
                    )
                    .order_by(Review.scheduled_for.asc())
                    .all()
                )
                
                earliest = all_pending[0]
                to_delete = all_pending[1:]
                
                for r in to_delete:
                    db.delete(r)
                
                print(f"  Deleted {len(to_delete)} duplicates. Kept ID {earliest.id} scheduled for {earliest.scheduled_for}")
            
            db.commit()
            print("Cleanup complete.")

    except Exception as e:
        print(f"Error during cleanup: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    cleanup()
