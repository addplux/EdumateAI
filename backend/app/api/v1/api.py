from fastapi import APIRouter
from app.api.v1.endpoints import auth, home, learn, tutor, progress, programming_qa, analytics, video_progress, lessons, video_management

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["authentication"])
api_router.include_router(home.router, prefix="/home", tags=["home"])
api_router.include_router(learn.router, prefix="/learn", tags=["learning"])
api_router.include_router(tutor.router, prefix="/tutor", tags=["tutoring"])
api_router.include_router(progress.router, prefix="/progress", tags=["progress"])
api_router.include_router(programming_qa.router, prefix="/programming-qa", tags=["programming-qa"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(video_progress.router, prefix="/video-progress", tags=["video-progress"])
api_router.include_router(lessons.router, prefix="/lessons", tags=["lessons"])
api_router.include_router(video_management.router, prefix="/video-management", tags=["video-management"])



















