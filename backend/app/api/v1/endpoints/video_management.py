"""
Video Management API Endpoints
Provides endpoints for managing and updating course videos
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.youtube_service import YouTubeService
from app.services.video_update_service import VideoUpdateService
from app.core.config import settings
from app.tasks.video_updater import video_updater
from typing import Optional
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/update-videos/{course_id}")
async def trigger_video_update(
    course_id: str,
    topic: str = Query(..., description="Programming topic to search for"),
    min_views: int = Query(5000, description="Minimum view count"),
    min_likes: int = Query(100, description="Minimum like count"),
    db: Session = Depends(get_db)
):
    """
    Manually trigger video update for a specific course
    
    Args:
        course_id: Course ID to update
        topic: Programming topic (e.g., "Python", "JavaScript")
        min_views: Minimum view count for quality filter
        min_likes: Minimum like count for quality filter
    """
    try:
        if not settings.YOUTUBE_API_KEY or settings.YOUTUBE_API_KEY == "your_youtube_api_key_here":
            raise HTTPException(
                status_code=503,
                detail="YouTube API key not configured. Please set YOUTUBE_API_KEY in .env"
            )
        
        youtube_service = YouTubeService(settings.YOUTUBE_API_KEY)
        update_service = VideoUpdateService(db, youtube_service)
        
        result = update_service.update_course_videos(
            course_id=course_id,
            topic=topic,
            min_views=min_views,
            min_likes=min_likes
        )
        
        if result['success']:
            return {
                "success": True,
                "message": result['message'],
                "course_id": course_id,
                "topic": topic,
                "updated_count": result['updated_count']
            }
        else:
            raise HTTPException(status_code=400, detail=result['message'])
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating videos for course {course_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/update-all-videos")
async def trigger_all_videos_update(db: Session = Depends(get_db)):
    """
    Manually trigger video update for all courses
    """
    try:
        if not settings.YOUTUBE_API_KEY or settings.YOUTUBE_API_KEY == "your_youtube_api_key_here":
            raise HTTPException(
                status_code=503,
                detail="YouTube API key not configured. Please set YOUTUBE_API_KEY in .env"
            )
        
        youtube_service = YouTubeService(settings.YOUTUBE_API_KEY)
        update_service = VideoUpdateService(db, youtube_service)
        
        results = update_service.update_all_courses()
        
        successful = sum(1 for r in results if r['success'])
        total_updated = sum(r['updated_count'] for r in results)
        
        return {
            "success": True,
            "message": f"Updated {successful}/{len(results)} courses",
            "total_videos_updated": total_updated,
            "results": results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating all videos: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search-videos")
async def search_youtube_videos(
    topic: str = Query(..., description="Programming topic to search for"),
    max_results: int = Query(10, ge=1, le=50, description="Number of results (1-50)")
):
    """
    Search for programming videos on YouTube
    
    Args:
        topic: Programming topic (e.g., "Python", "JavaScript")
        max_results: Number of videos to return (1-50)
    """
    try:
        if not settings.YOUTUBE_API_KEY or settings.YOUTUBE_API_KEY == "your_youtube_api_key_here":
            raise HTTPException(
                status_code=503,
                detail="YouTube API key not configured. Please set YOUTUBE_API_KEY in .env"
            )
        
        youtube_service = YouTubeService(settings.YOUTUBE_API_KEY)
        videos = youtube_service.search_programming_videos(topic, max_results)
        
        return {
            "topic": topic,
            "count": len(videos),
            "videos": videos
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching videos: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/update-summary")
async def get_update_summary(db: Session = Depends(get_db)):
    """
    Get summary of recent video updates
    """
    try:
        youtube_service = YouTubeService(settings.YOUTUBE_API_KEY) if settings.YOUTUBE_API_KEY else None
        if not youtube_service:
            raise HTTPException(status_code=503, detail="YouTube service not available")
        
        update_service = VideoUpdateService(db, youtube_service)
        summary = update_service.get_update_summary()
        
        return summary
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting update summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/trigger-scheduled-update")
async def trigger_scheduled_update():
    """
    Manually trigger the scheduled monthly update (for testing)
    """
    try:
        video_updater.update_now()
        return {
            "success": True,
            "message": "Video update triggered successfully"
        }
    except Exception as e:
        logger.error(f"Error triggering scheduled update: {e}")
        raise HTTPException(status_code=500, detail=str(e))
