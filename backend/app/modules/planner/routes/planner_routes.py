from fastapi import (
    APIRouter,
)

from app.modules.planner.controllers.planner_controller import (

    generate_planner,

    get_today_planner,

    get_dashboard,
    complete_task,
)

router = APIRouter(
    prefix="/planner",
    tags=["Planner"],
)

# =========================================================
# GENERATE
# =========================================================

router.add_api_route(

    "/generate",

    generate_planner,

    methods=["POST"],
)

# =========================================================
# TODAY
# =========================================================

router.add_api_route(

    "/today",

    get_today_planner,

    methods=["GET"],
)

# =========================================================
# DASHBOARD
# =========================================================

router.add_api_route(

    "/dashboard",

    get_dashboard,

    methods=["GET"],
)

router.post(
    "/tasks/{task_id}/complete"
)(
    complete_task
)