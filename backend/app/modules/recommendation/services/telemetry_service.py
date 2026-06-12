from sqlalchemy.orm import Session
from app.modules.recommendation.models.recommendation_snapshot import RecommendationSnapshot
from typing import Dict

class TelemetryService:
    
    @staticmethod
    def log_ai_usage(
        db: Session, 
        snapshot_id: int, 
        usage_data: Dict, 
        latency_ms: int
    ):
        """
        Updates a RecommendationSnapshot with token usage and performance data.
        """
        snapshot = db.query(RecommendationSnapshot).get(snapshot_id)
        if snapshot:
            snapshot.total_tokens = usage_data.get("total_token_count", 0)
            snapshot.prompt_tokens = usage_data.get("prompt_token_count", 0)
            snapshot.completion_tokens = usage_data.get("candidates_token_count", 0)
            snapshot.latency_ms = latency_ms
            
            # Simple cost estimation (Gemini 2.0 Flash approx rates)
            # $0.10 / 1M tokens input, $0.40 / 1M tokens output
            input_cost = (snapshot.prompt_tokens / 1_000_000) * 0.10
            output_cost = (snapshot.completion_tokens / 1_000_000) * 0.40
            snapshot.estimated_cost = round(input_cost + output_cost, 6)
            
            db.commit()

    @staticmethod
    def track_generation_quality(db: Session, snapshot_id: int, topic_count: int):
        """
        Tracks quality metrics for the generated plan.
        """
        snapshot = db.query(RecommendationSnapshot).get(snapshot_id)
        if snapshot:
            snapshot.topic_count = topic_count
            db.commit()
