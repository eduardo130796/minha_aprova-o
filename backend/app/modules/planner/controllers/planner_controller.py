from fastapi import (
    Depends,
)

from sqlalchemy.orm import Session

from app.database.session import (
    get_db,
)

from app.modules.planner.services.planner_service import (
    PlannerService,
)
from app.modules.planner.schemas.planner_response import (
    TaskCompleteResponse
)

from app.modules.recommendation.services.adaptive_planning import (
    AdaptivePlanningService,
)
from app.modules.planner.services.task_completion_service import (
    TaskCompletionService
)


async def generate_planner(
    force: bool = False,
    db: Session = Depends(get_db),
):

    return await (
        AdaptivePlanningService
        .generate_daily_plan(
            db=db,
            force=force,
        )
    )


async def get_today_planner(
    db: Session = Depends(get_db),
):

    return await (
        PlannerService
        .get_today_mission(
            db
        )
    )


async def get_dashboard(
    db: Session = Depends(get_db),
):

    return (
        PlannerService
        .get_dashboard_overview(
            db
        )
    )

async def complete_task(
    task_id: int,
    db: Session = Depends(get_db),
) -> TaskCompleteResponse:

    result = (
        TaskCompletionService
        .complete_task(
            db=db,
            task_id=task_id,
        )
    )

    return TaskCompleteResponse(**result)