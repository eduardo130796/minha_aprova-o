from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.session import get_db
from app.modules.curriculum.services.curriculum_service import CurriculumService
from app.shared.schemas import BaseResponse

router = APIRouter(prefix="/curriculum", tags=["curriculum"])

@router.get("/edital", response_model=BaseResponse)
async def get_edital(db: Session = Depends(get_db)):
    edital = CurriculumService.get_edital_completo(db)
    return BaseResponse(data=edital)
