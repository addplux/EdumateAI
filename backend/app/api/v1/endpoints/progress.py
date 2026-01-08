from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from app.core.database import get_db
from app.models.progress import (
    Enrollment, LessonProgress, StudySession, Achievement, UserAnswer
)
from app.models.course import Course, Lesson, QuizQuestion
from app.api.v1.endpoints.auth import get_current_user
from app.services.ai_service import ai_service
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta

router = APIRouter()

@router.get("/overview")
async def get_progress_overview(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get overall progress overview"""
    user_id = current_user["user_id"]
    
    # If database is not available, return default values
    if db is None:
        return {
            "total_courses": 0,
            "completed_courses": 0,
            "completion_rate": 0,
            "total_lessons_completed": 0,
            "total_study_time_minutes": 0,
            "average_quiz_score": 0,
            "current_streak": 0,
            "total_achievements": 0
        }
    
    try:
        # Get user info
        from app.models.user import User
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Calculate various progress metrics
        total_enrollments = db.query(func.count(Enrollment.id)).filter(
            Enrollment.user_id == user_id
        ).scalar() or 0
        
        completed_courses = db.query(func.count(Enrollment.id)).filter(
            and_(Enrollment.user_id == user_id, Enrollment.is_completed == True)
        ).scalar() or 0
        
        total_lessons_completed = db.query(func.count(LessonProgress.id)).filter(
            and_(LessonProgress.user_id == user_id, LessonProgress.is_completed == True)
        ).scalar() or 0
        
        total_study_time = db.query(func.sum(StudySession.duration_minutes)).filter(
            StudySession.user_id == user_id
        ).scalar() or 0
        
        # Calculate average quiz score
        avg_quiz_score = db.query(func.avg(UserAnswer.points_earned)).filter(
            UserAnswer.user_id == user_id
        ).scalar() or 0
        
        # Get current streak
        current_streak = user.streak_days or 0
        
        # Calculate completion rate
        completion_rate = (completed_courses / total_enrollments * 100) if total_enrollments > 0 else 0
        
        return {
            "total_courses": total_enrollments,
            "completed_courses": completed_courses,
            "completion_rate": completion_rate,
            "total_lessons_completed": total_lessons_completed,
            "total_study_time_minutes": total_study_time,
            "average_quiz_score": round(avg_quiz_score, 2),
            "current_streak": current_streak,
            "total_achievements": db.query(func.count(Achievement.id)).filter(
                Achievement.user_id == user_id
            ).scalar() or 0
        }
    except HTTPException:
        raise
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error getting progress overview: {e}")
        # Return default values on error
        return {
            "total_courses": 0,
            "completed_courses": 0,
            "completion_rate": 0,
            "total_lessons_completed": 0,
            "total_study_time_minutes": 0,
            "average_quiz_score": 0,
            "current_streak": 0,
            "total_achievements": 0
        }

@router.get("/courses")
async def get_course_progress(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get progress for all enrolled courses"""
    user_id = current_user["user_id"]
    
    # If database is not available, return empty list
    if db is None:
        return {"courses": []}
    
    try:
        # Get enrolled courses with progress
        enrollments = db.query(Enrollment, Course).join(
            Course, Enrollment.course_id == Course.id
        ).filter(Enrollment.user_id == user_id).all()
        
        course_progress = []
        
        for enrollment, course in enrollments:
            # Get lesson progress for this course
            lesson_progress = db.query(LessonProgress).filter(
                and_(
                    LessonProgress.user_id == user_id,
                    LessonProgress.enrollment_id == enrollment.id
                )
            ).all()
            
            completed_lessons = len([lp for lp in lesson_progress if lp.is_completed])
            total_lessons = db.query(func.count(Lesson.id)).filter(
                and_(Lesson.course_id == course.id, Lesson.is_published == True)
            ).scalar() or 0
            
            # Calculate time spent on this course
            course_study_time = db.query(func.sum(StudySession.duration_minutes)).filter(
                and_(
                    StudySession.user_id == user_id,
                    StudySession.course_id == course.id
                )
            ).scalar() or 0
            
            course_progress.append({
                "course_id": course.id,
                "course_title": course.title,
                "course_description": course.description,
                "thumbnail_url": course.thumbnail_url,
                "difficulty_level": course.difficulty_level,
                "enrolled_at": enrollment.enrolled_at,
                "completed_at": enrollment.completed_at,
                "is_completed": enrollment.is_completed,
                "progress_percentage": enrollment.progress_percentage,
                "completed_lessons": completed_lessons,
                "total_lessons": total_lessons,
                "study_time_minutes": course_study_time,
                "last_accessed": enrollment.last_accessed_at
            })
        
        return {"courses": course_progress}
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error getting course progress: {e}")
        return {"courses": []}

@router.get("/courses/{course_id}")
async def get_course_detailed_progress(
    course_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get detailed progress for a specific course"""
    user_id = current_user["user_id"]
    
    # If database is not available, return default progress
    if db is None:
        return {
            "course": {
                "id": course_id,
                "title": "Course",
                "description": "",
                "difficulty_level": "beginner",
                "estimated_duration": 0
            },
            "enrollment": {
                "enrolled_at": None,
                "completed_at": None,
                "is_completed": False,
                "progress_percentage": 0
            },
            "lessons": []
        }
    
    try:
        # Check if user is enrolled
        enrollment = db.query(Enrollment).filter(
            and_(Enrollment.user_id == user_id, Enrollment.course_id == course_id)
        ).first()
        
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Not enrolled in this course"
            )
        
        # Get course info
        course = db.query(Course).filter(Course.id == course_id).first()
        
        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found"
            )
        
        # Get lessons with progress
        lessons = db.query(Lesson).filter(
            Lesson.course_id == course_id,
            Lesson.is_published == True
        ).order_by(Lesson.order_index).all()
        
        lesson_progress = []
        for lesson in lessons:
            progress = db.query(LessonProgress).filter(
                and_(
                    LessonProgress.user_id == user_id,
                    LessonProgress.lesson_id == lesson.id
                )
            ).first()
            
            # Get quiz questions for this lesson
            quiz_questions = db.query(QuizQuestion).filter(
                QuizQuestion.lesson_id == lesson.id
            ).count()
            
            # Get user's quiz performance
            quiz_performance = db.query(
                func.avg(UserAnswer.points_earned),
                func.count(UserAnswer.id)
            ).join(QuizQuestion).filter(
                and_(
                    UserAnswer.user_id == user_id,
                    QuizQuestion.lesson_id == lesson.id
                )
            ).first()
            
            avg_score = quiz_performance[0] if quiz_performance and quiz_performance[0] else 0
            questions_answered = quiz_performance[1] if quiz_performance and quiz_performance[1] else 0
            
            lesson_progress.append({
                "lesson_id": lesson.id,
                "title": lesson.title,
                "description": lesson.description,
                "duration": lesson.duration,
                "lesson_type": lesson.lesson_type,
                "order_index": lesson.order_index,
                "is_completed": progress.is_completed if progress else False,
                "progress_percentage": progress.progress_percentage if progress else 0,
                "time_spent": progress.time_spent if progress else 0,
                "started_at": progress.started_at if progress else None,
                "completed_at": progress.completed_at if progress else None,
                "quiz_questions": quiz_questions,
                "quiz_questions_answered": questions_answered,
                "average_quiz_score": round(avg_score, 2)
            })
        
        return {
            "course": {
                "id": course.id,
                "title": course.title,
                "description": course.description,
                "difficulty_level": course.difficulty_level,
                "estimated_duration": course.estimated_duration
            },
            "enrollment": {
                "enrolled_at": enrollment.enrolled_at,
                "completed_at": enrollment.completed_at,
                "is_completed": enrollment.is_completed,
                "progress_percentage": enrollment.progress_percentage
            },
            "lessons": lesson_progress
        }
    except HTTPException:
        raise
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error getting course progress: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving course progress"
        )

# Add alias route for frontend compatibility (singular "course" instead of "courses")
@router.get("/course/{course_id}")
async def get_course_progress_alias(
    course_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Alias for get_course_detailed_progress to match frontend expectations"""
    return await get_course_detailed_progress(course_id, current_user, db)

@router.get("/study-sessions")
async def get_study_sessions(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's study sessions"""
    user_id = current_user["user_id"]
    
    sessions = db.query(StudySession).filter(
        StudySession.user_id == user_id
    ).order_by(desc(StudySession.started_at)).offset(offset).limit(limit).all()
    
    return {
        "sessions": [
            {
                "id": session.id,
                "course_id": session.course_id,
                "lesson_id": session.lesson_id,
                "duration_minutes": session.duration_minutes,
                "session_type": session.session_type,
                "started_at": session.started_at,
                "ended_at": session.ended_at,
                "notes": session.notes
            }
            for session in sessions
        ]
    }

@router.post("/study-sessions")
async def create_study_session(
    course_id: Optional[str] = None,
    lesson_id: Optional[str] = None,
    session_type: str = "study",
    notes: Optional[Dict[str, Any]] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start a new study session"""
    user_id = current_user["user_id"]
    
    study_session = StudySession(
        user_id=user_id,
        course_id=course_id,
        lesson_id=lesson_id,
        session_type=session_type,
        notes=notes
    )
    
    db.add(study_session)
    db.commit()
    db.refresh(study_session)
    
    return {
        "message": "Study session started",
        "session_id": study_session.id
    }

@router.put("/study-sessions/{session_id}/end")
async def end_study_session(
    session_id: str,
    duration_minutes: int,
    notes: Optional[Dict[str, Any]] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """End a study session"""
    user_id = current_user["user_id"]
    
    session = db.query(StudySession).filter(
        and_(StudySession.id == session_id, StudySession.user_id == user_id)
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Study session not found"
        )
    
    session.ended_at = datetime.utcnow()
    session.duration_minutes = duration_minutes
    if notes:
        session.notes = notes
    
    # Update user's total study time
    from app.models.user import User
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.total_study_time += duration_minutes
    
    db.commit()
    
    return {"message": "Study session ended successfully"}

@router.get("/achievements")
async def get_achievements(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's achievements"""
    user_id = current_user["user_id"]
    
    achievements = db.query(Achievement).filter(
        Achievement.user_id == user_id
    ).order_by(desc(Achievement.earned_at)).all()
    
    return {
        "achievements": [
            {
                "id": achievement.id,
                "title": achievement.title,
                "description": achievement.description,
                "icon_url": achievement.icon_url,
                "points": achievement.points,
                "achievement_type": achievement.achievement_type,
                "earned_at": achievement.earned_at
            }
            for achievement in achievements
        ]
    }

@router.get("/analytics")
async def get_learning_analytics(
    days: int = Query(30, ge=1, le=365),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get learning analytics for the specified period"""
    user_id = current_user["user_id"]
    
    # Calculate date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    # Get study time by day
    daily_study_time = []
    for i in range(days):
        day = (end_date - timedelta(days=i)).date()
        day_study_time = db.query(func.sum(StudySession.duration_minutes)).filter(
            and_(
                StudySession.user_id == user_id,
                func.date(StudySession.started_at) == day
            )
        ).scalar() or 0
        
        daily_study_time.append({
            "date": day.isoformat(),
            "study_time": day_study_time
        })
    
    # Get course completion rate over time
    course_completions = db.query(
        func.date(Enrollment.completed_at).label('date'),
        func.count(Enrollment.id).label('count')
    ).filter(
        and_(
            Enrollment.user_id == user_id,
            Enrollment.is_completed == True,
            Enrollment.completed_at >= start_date
        )
    ).group_by(func.date(Enrollment.completed_at)).all()
    
    # Get quiz performance over time
    quiz_performance = db.query(
        func.date(UserAnswer.answered_at).label('date'),
        func.avg(UserAnswer.points_earned).label('avg_score'),
        func.count(UserAnswer.id).label('questions_answered')
    ).filter(
        and_(
            UserAnswer.user_id == user_id,
            UserAnswer.answered_at >= start_date
        )
    ).group_by(func.date(UserAnswer.answered_at)).all()
    
    return {
        "period_days": days,
        "daily_study_time": daily_study_time,
        "course_completions": [
            {"date": str(date), "count": count}
            for date, count in course_completions
        ],
        "quiz_performance": [
            {
                "date": str(date),
                "average_score": round(avg_score, 2),
                "questions_answered": questions_answered
            }
            for date, avg_score, questions_answered in quiz_performance
        ]
    }

@router.post("/ai-analysis")
async def get_ai_learning_analysis(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get AI-powered learning progress analysis"""
    user_id = current_user["user_id"]
    
    # Get user data for analysis
    from app.models.user import User
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Gather learning data
    completed_courses = db.query(func.count(Enrollment.id)).filter(
        and_(Enrollment.user_id == user_id, Enrollment.is_completed == True)
    ).scalar() or 0
    
    avg_quiz_score = db.query(func.avg(UserAnswer.points_earned)).filter(
        UserAnswer.user_id == user_id
    ).scalar() or 0
    
    user_data = {
        "total_study_time": user.total_study_time,
        "streak_days": user.streak_days,
        "completed_courses": completed_courses,
        "avg_quiz_score": round(avg_quiz_score, 2),
        "learning_goals": user.learning_goals,
        "difficulty_level": user.difficulty_level
    }
    
    try:
        analysis = await ai_service.analyze_learning_progress(user_data)
        return analysis
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI analysis failed: {str(e)}"
        )



















