import sys
import unittest
from unittest.mock import MagicMock
from sqlalchemy.orm import Session

# Add backend to path
sys.path.append('backend') or sys.path.append('c:/Users/user/Desktop/minha_aprovacao/backend')

from app.modules.curriculum.services.curriculum_service import CurriculumService
from app.modules.curriculum.models.curriculum import Subject, Topic
from app.modules.progress_engine.models.progress import TopicProgress, Review, ReviewStatus

class TestCurriculumService(unittest.TestCase):
    def test_get_edital_completo_no_crash(self):
        db = MagicMock(spec=Session)
        
        # Mock Subject
        subject = Subject(id=1, name="Test Subject")
        topic = Topic(id=10, name="Test Topic", subject=subject)
        subject.topics = [topic]
        
        # Mock TopicProgress
        progress = TopicProgress(
            topic_id=10,
            total_questions=10,
            total_correct=8,
            mastery_score=80.0,
            domain_score=90.0,
            retention_score=75.0,
            backlog_score=10.0,
            status="em andamento",
            strategic_priority=50.0
        )
        
        # Setup DB queries
        db.query.return_value.options.return_value.all.return_value = [subject]
        
        # We need to handle multiple queries
        def side_effect(model):
            mock_query = MagicMock()
            if model == Subject:
                mock_query.options.return_value.all.return_value = [subject]
            elif model == TopicProgress:
                mock_query.all.return_value = [progress]
            elif model == Review:
                mock_query.filter.return_value.all.return_value = []
            return mock_query
            
        db.query.side_effect = side_effect
        
        try:
            result = CurriculumService.get_edital_completo(db)
            print("Successfully executed get_edital_completo")
            # print(result)
            
            # Basic validation of the result structure
            self.assertEqual(len(result), 1)
            self.assertEqual(result[0]["name"], "Test Subject")
            self.assertEqual(len(result[0]["topics"]), 1)
            self.assertEqual(result[0]["topics"][0]["name"], "Test Topic")
            self.assertEqual(result[0]["topics"][0]["status"], "em andamento")
            self.assertEqual(result[0]["topics"][0]["weight"], 1.0)
            
        except Exception as e:
            self.fail(f"CurriculumService.get_edital_completo raised {type(e).__name__} unexpectedly: {e}")

if __name__ == '__main__':
    unittest.main()
