"""
Analytics API endpoints for real learner performance data
"""

from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional
from pydantic import BaseModel
from app.services.analytics_service import analytics_service
from app.core.database import get_db

router = APIRouter()

class LearningSession(BaseModel):
    course_id: str
    lesson_id: str
    duration_minutes: int
    completion_percentage: float
    difficulty_level: str = "beginner"

class AnalyticsResponse(BaseModel):
    performance_metrics: Dict[str, Any]
    learning_pace: Dict[str, Any]
    skill_progression: Dict[str, Any]
    time_analytics: Dict[str, Any]
    recent_sessions: list
    analytics_summary: Dict[str, Any]

@router.post("/track-session")
async def track_learning_session(
    session_data: LearningSession,
    user_id: str = Query(..., description="User ID"),
    db: Session = Depends(get_db)
):
    """Track a learning session"""
    try:
        session = analytics_service.track_learning_session(
            user_id=user_id,
            course_id=session_data.course_id,
            lesson_id=session_data.lesson_id,
            duration_minutes=session_data.duration_minutes,
            completion_percentage=session_data.completion_percentage,
            difficulty_level=session_data.difficulty_level,
            db=db
        )
        return {
            "message": "Session tracked successfully",
            "session": session,
            "efficiency_score": session.get('efficiency_score', 0)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/user/{user_id}", response_model=AnalyticsResponse)
async def get_user_analytics(user_id: str, db: Session = Depends(get_db)):
    """Get comprehensive analytics for a user"""
    try:
        analytics = analytics_service.get_user_analytics(user_id, db=db)
        return AnalyticsResponse(**analytics)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/performance/{user_id}")
async def get_performance_metrics(user_id: str, db: Session = Depends(get_db)):
    """Get performance metrics for a user"""
    try:
        analytics = analytics_service.get_user_analytics(user_id, db=db)
        return {
            "performance_metrics": analytics.get('performance_metrics', {}),
            "learning_level": analytics.get('analytics_summary', {}).get('learning_level', 'Beginner')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/pace/{user_id}")
async def get_learning_pace(user_id: str, db: Session = Depends(get_db)):
    """Get learning pace analytics for a user"""
    try:
        analytics = analytics_service.get_user_analytics(user_id, db=db)
        return {
            "learning_pace": analytics.get('learning_pace', {}),
            "pace_trend": analytics.get('learning_pace', {}).get('pace_trend', 'insufficient_data')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/skills/{user_id}")
async def get_skill_progression(user_id: str, db: Session = Depends(get_db)):
    """Get skill progression for a user"""
    try:
        analytics = analytics_service.get_user_analytics(user_id, db=db)
        return {
            "skill_progression": analytics.get('skill_progression', {}),
            "total_skills": len(analytics.get('skill_progression', {}))
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/time-patterns/{user_id}")
async def get_time_patterns(user_id: str, db: Session = Depends(get_db)):
    """Get learning time patterns for a user"""
    try:
        analytics = analytics_service.get_user_analytics(user_id, db=db)
        return {
            "time_analytics": analytics.get('time_analytics', {}),
            "peak_learning_time": analytics.get('time_analytics', {}).get('peak_learning_hour', 0),
            "peak_learning_day": analytics.get('time_analytics', {}).get('peak_learning_day', 'Monday'),
            "learning_streak": analytics.get('time_analytics', {}).get('learning_streak_days', 0)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/recommendations/{user_id}")
async def get_learning_recommendations(user_id: str, db: Session = Depends(get_db)):
    """Get personalized learning recommendations"""
    try:
        analytics = analytics_service.get_user_analytics(user_id, db=db)
        summary = analytics.get('analytics_summary', {})
        return {
            "learning_level": summary.get('learning_level', 'Beginner'),
            "recommendations": summary.get('next_goals', []),
            "main_recommendation": summary.get('recommendation', 'Keep learning!')
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/progress-trend/{user_id}")
async def get_progress_trend(user_id: str, days: int = 30, db: Session = Depends(get_db)):
    """Get progress trend over specified days"""
    try:
        analytics = analytics_service.get_user_analytics(user_id, db=db)
        recent_sessions = analytics.get('recent_sessions', [])
        
        # Calculate trend data
        if not recent_sessions:
            return {
                "trend": "no_data",
                "improvement_rate": 0,
                "sessions_count": 0
            }
        
        # Calculate improvement rate
        if len(recent_sessions) >= 2:
            recent_avg = sum(s.get('completion_percentage', 0) for s in recent_sessions[-5:]) / min(5, len(recent_sessions))
            older_avg = sum(s.get('completion_percentage', 0) for s in recent_sessions[:-5]) / max(1, len(recent_sessions) - 5)
            improvement_rate = ((recent_avg - older_avg) / older_avg * 100) if older_avg > 0 else 0
        else:
            improvement_rate = 0
        
        return {
            "trend": "improving" if improvement_rate > 5 else "stable" if improvement_rate > -5 else "declining",
            "improvement_rate": round(improvement_rate, 1),
            "sessions_count": len(recent_sessions),
            "recent_performance": round(sum(s.get('completion_percentage', 0) for s in recent_sessions) / len(recent_sessions), 1)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))