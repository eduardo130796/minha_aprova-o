from fastapi import (
    APIRouter,
    Depends
)

from sqlalchemy.orm import Session

from app.database.session import (
    get_db
)

from app.modules.review.services.review_service import (
    ReviewService
)

router = APIRouter(
    prefix="/reviews",
    tags=["Reviews"]
)


@router.patch(
    "/{review_id}/complete"
)
async def complete_review(
    review_id: int,
    db: Session = Depends(get_db)
):

    return (
        ReviewService
        .complete_review(
            db,
            review_id
        )
    )

@router.get("/")
async def get_reviews(
    db: Session = Depends(get_db)
):

    return (
        ReviewService.get_reviews_dashboard(db)
    )