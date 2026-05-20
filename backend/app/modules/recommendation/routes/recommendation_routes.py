from fastapi import APIRouter

from app.modules.recommendation.controllers.recommendation_controller import (

    get_today_focus,

    generate_recommendation
)

router = APIRouter()


router.add_api_route(
    "/today",
    get_today_focus,
    methods=["GET"]
)

router.add_api_route(
    "/generate",
    generate_recommendation,
    methods=["POST"]
)