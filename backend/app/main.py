from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.modules.recommendation.routes.recommendation_routes import (
    router as recommendation_router
)
from app.database.session import SessionLocal

from app.database.init_db import init_db
from app.modules.review.controllers.review_controller import (
    router as review_router
)
from app.core.exceptions import BaseAppException, app_exception_handler, http_exception_handler
from fastapi import HTTPException

app = FastAPI(
    title="Minha Aprovação API",
    description="Premium Gamified Study Platform API",
    version="1.0.0",
)

# Exception Handlers
app.add_exception_handler(BaseAppException, app_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)

from app.modules.study.controllers.study_controller import router as study_router
from app.modules.dashboard.controllers.dashboard_controller import router as dashboard_router
from app.modules.curriculum.controllers.curriculum_controller import router as curriculum_router

app.include_router(study_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")
app.include_router(curriculum_router, prefix="/api/v1")
app.include_router(review_router, prefix="/api/v1")
app.include_router(recommendation_router, prefix="/api/v1/recommendations")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173",],  # Initially open for development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.on_event("startup")
async def startup_event():

    db = SessionLocal()

    try:

        init_db(db)

    finally:

        db.close()
@app.get("/health")
async def health_check():
    return {"status": "ok", "message": "Minha Aprovação API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
