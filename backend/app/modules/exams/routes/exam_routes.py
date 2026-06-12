from fastapi import APIRouter

from app.modules.exams.controllers.exam_controller import (
    upload_edital,
)

router = APIRouter()


router.add_api_route(
    "/upload",
    upload_edital,
    methods=["POST"],
)