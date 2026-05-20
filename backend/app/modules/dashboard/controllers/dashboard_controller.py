from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.modules.dashboard.services.dashboard_service import DashboardService
from app.shared.schemas import BaseResponse

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/summary", response_model=BaseResponse)
async def get_dashboard_summary(db: Session = Depends(get_db)):
    summary = DashboardService.get_summary(db)
    return BaseResponse(data=summary)
