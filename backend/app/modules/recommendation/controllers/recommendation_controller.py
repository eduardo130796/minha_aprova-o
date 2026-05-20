from fastapi import Depends

from sqlalchemy.orm import Session

from app.database.session import get_db

from app.modules.recommendation.services.recommendation_service import (
    RecommendationService
)

from app.modules.recommendation.services.recommendation_generator import (
    RecommendationGenerator
)


async def get_today_focus(
    db: Session = Depends(get_db)
):

    return await (
        RecommendationService
        .get_today_focus(db)
    )


async def generate_recommendation(
    force: bool = False,
    db: Session = Depends(get_db)
):

    return await (
        RecommendationGenerator
        .generate_daily(
            db=db,
            force=force
        )
    )