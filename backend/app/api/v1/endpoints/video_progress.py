"""
Video Progress API endpoints
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session
from typing import Dict, Optional
from pydantic import BaseModel
from app.core.database import get_db
from app.core.local_database import get_local_db
from app.api.v1.endpoints.auth import get_current_user, get_current_user_optional
from app.services.database_video_progress_service import DatabaseVideoProgressService

router = APIRouter()

class VideoProgressUpdate(BaseModel):
    video_id: str
    course_id: Optional[str] = None
    lesson_id: Optional[str] = None
    watched_percentage: Optional[float] = None
    current_time: Optional[float] = 0.0
    duration: Optional[float] = 0.0  # total_duration
    is_paused: Optional[bool] = False
    completion_percentage: Optional[float] = None

class VideoProgressResponse(BaseModel):
    video_id: str
    watched_percentage: float
    completed: bool
    current_time: Optional[float] = 0.0
    total_duration: Optional[float] = 0.0
    last_watched: Optional[str] = None
    watch_count: Optional[int] = 0

class CourseProgressResponse(BaseModel):
    progress_percentage: float
    videos_watched: int
    total_videos: int
    completed_videos: int

@router.post("/track/start", response_model=VideoProgressResponse)
async def start_video_tracking(
    video_id: str = Query(..., description="Video ID"),
    course_id: Optional[str] = Query(None, description="Course ID"),
    lesson_id: Optional[str] = Query(None, description="Lesson ID"),
    current_user: dict = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
    local_db: Session = Depends(get_local_db)
):
    """Start tracking video progress"""
    try:
        user_id = current_user["user_id"]
        ip_address = current_user.get("ip_address")
        service = DatabaseVideoProgressService(db, local_db)
        
        # Initialize video progress at 0%
        result = service.update_video_progress(
            user_id=user_id,
            video_id=video_id,
            course_id=course_id,
            lesson_id=lesson_id,
            watched_percentage=0.0,
            current_time=0.0,
            ip_address=ip_address
        )
        return VideoProgressResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/track/progress", response_model=VideoProgressResponse)
async def update_video_progress(
    progress_data: VideoProgressUpdate,
    current_user: dict = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
    local_db: Session = Depends(get_local_db)
):
    """Update video progress"""
    try:
        user_id = current_user["user_id"]
        ip_address = current_user.get("ip_address")
        service = DatabaseVideoProgressService(db, local_db)
        
        # Calculate watched percentage if not provided
        watched_percentage = progress_data.watched_percentage
        total_duration = progress_data.duration or 0.0
        
        if watched_percentage is None and progress_data.completion_percentage is not None:
            watched_percentage = progress_data.completion_percentage
        elif watched_percentage is None and total_duration > 0 and progress_data.current_time:
            watched_percentage = (progress_data.current_time / total_duration) * 100
        
        result = service.update_video_progress(
            user_id=user_id,
            video_id=progress_data.video_id,
            course_id=progress_data.course_id,
            lesson_id=progress_data.lesson_id,
            watched_percentage=watched_percentage or 0.0,
            current_time=progress_data.current_time or 0.0,
            total_duration=total_duration,
            ip_address=ip_address
        )
        return VideoProgressResponse(**result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/progress", response_model=VideoProgressResponse)
async def get_video_progress(
    video_id: str = Query(..., description="Video ID"),
    course_id: Optional[str] = Query(None, description="Course ID"),
    current_user: dict = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
    local_db: Session = Depends(get_local_db)
):
    """Get current video progress"""
    try:
        user_id = current_user["user_id"]
        service = DatabaseVideoProgressService(db, local_db)
        
        progress = service.get_video_progress(user_id, video_id, course_id)
        return VideoProgressResponse(
            video_id=video_id,
            watched_percentage=progress.get('watched_percentage', 0),
            completed=progress.get('completed', False),
            current_time=progress.get('current_time', 0.0),
            total_duration=progress.get('total_duration', 0.0),
            last_watched=progress.get('last_watched'),
            watch_count=progress.get('watch_count', 0)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/course/{course_id}", response_model=CourseProgressResponse)
async def get_course_progress(
    course_id: str,
    current_user: dict = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
    local_db: Session = Depends(get_local_db)
):
    """Get overall course progress"""
    try:
        user_id = current_user["user_id"]
        service = DatabaseVideoProgressService(db, local_db)
        
        progress = service.get_course_progress(user_id, course_id)
        return CourseProgressResponse(**progress)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/complete")
async def mark_video_completed(
    video_id: str = Query(..., description="Video ID"),
    course_id: Optional[str] = Query(None, description="Course ID"),
    current_user: dict = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
    local_db: Session = Depends(get_local_db)
):
    """Mark a video as completed"""
    try:
        user_id = current_user["user_id"]
        service = DatabaseVideoProgressService(db, local_db)
        
        result = service.mark_video_completed(user_id, video_id, course_id)
        return {"message": "Video marked as completed", "result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user/progress")
async def get_user_progress(
    current_user: dict = Depends(get_current_user_optional),
    db: Session = Depends(get_db),
    local_db: Session = Depends(get_local_db)
):
    """Get progress for all courses for a user"""
    try:
        user_id = current_user["user_id"]
        service = DatabaseVideoProgressService(db, local_db)
        
        progress = service.get_user_progress(user_id)
        return {"user_id": user_id, "progress": progress}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/course/{course_id}/reset")
async def reset_course_progress(
    course_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
    local_db: Session = Depends(get_local_db)
):
    """Reset progress for a course"""
    try:
        user_id = current_user["user_id"]
        service = DatabaseVideoProgressService(db, local_db)
        
        success = service.reset_course_progress(user_id, course_id)
        if success:
            return {"message": f"Progress reset for course {course_id}"}
        else:
            raise HTTPException(status_code=404, detail="Course progress not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))