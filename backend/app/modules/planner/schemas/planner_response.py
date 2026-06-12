from pydantic import BaseModel

from typing import (
    List,
    Optional,
    Dict,
    Any,
)
from pydantic import BaseModel
from typing import Optional


class PlannerTaskResponse(BaseModel):

    id: Optional[int] = None

    task_type: str

    priority: Optional[str] = None

    subject_name: str

    topic_name: str

    questions: Optional[int] = 0

    recommended_mode: Optional[str] = None

    estimated_effort: Optional[int] = 30

    cognitive_load: Optional[str] = "medium"

    reason: Optional[str] = None

    completed: Optional[bool] = False

    is_bonus: bool = False


class MissionMetricsResponse(BaseModel):

    coverage: float = 0

    retention: float = 0

    mastery: float = 0

    backlog: float = 0


class PlannerMissionResponse(BaseModel):

    planning_mode: str

    headline: str

    focus: str

    motivation: Optional[str] = None


class PlannerTodayResponse(BaseModel):

    mission: PlannerMissionResponse

    metrics: MissionMetricsResponse

    tasks: List[PlannerTaskResponse]

    bonus_unlocked: bool = False

    bonus_tasks: List[PlannerTaskResponse] = []

    insights: List[str] = []

    warnings: List[str] = []

    generated_at: str


class DashboardOverviewResponse(BaseModel):

    total_topics: int

    mastered_topics: int

    overdue_reviews: int

    overall_retention: float

    overall_mastery: float

    total_questions: int

    accuracy: float

    study_streak: int

    coverage_percentage: float
    readiness_score: float = 0

    risk_level: str = "unknown"

    blind_spots_count: int = 0

class TaskCompleteResponse(BaseModel):

    success: bool

    task_id: int

    completed: bool

    completion_date: Optional[str] = None