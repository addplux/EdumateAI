from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from app.core.database import get_db
from app.models.user import User
from app.models.course import Course
from app.models.progress import StudySession, Achievement, Enrollment
from app.models.tutor import ChatSession
from app.api.v1.endpoints.auth import get_current_user
from app.services.recommendation_service import recommendation_service
from app.services.student_analytics_service import student_analytics_service
from app.services.cache_service import cache_service, get_dashboard_cache_key, invalidate_user_cache
from app.services.supabase_service import supabase_service
from typing import Dict, Any, List
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/dashboard")
async def get_dashboard_data(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dashboard data for the home screen"""
    user_id = current_user["user_id"]
    
    # Check cache first (before any database queries)
    cache_key = get_dashboard_cache_key(user_id)
    cached_data = cache_service.get(cache_key)
    
    if cached_data:
        logger.info(f"Dashboard cache hit for user {user_id}")
        return cached_data
    
    # Get user info - try Supabase first, fallback to SQLAlchemy
    user_data = await supabase_service.get_user_by_id(user_id)
    
    if not user_data:
        # Fallback to SQLAlchemy for backwards compatibility
        if db is not None:
            try:
                user = db.query(User).filter(User.id == user_id).first()
                if not user:
                    raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="User not found"
                    )
                # Convert SQLAlchemy user to dict format
                user_data = {
                    "id": user.id,
                    "email": user.email,
                    "username": user.username,
                    "full_name": user.full_name,
                    "avatar_url": user.avatar_url,
                    "streak_days": user.streak_days or 0,
                    "total_study_time": user.total_study_time or 0,
                    "daily_goal_minutes": user.daily_goal_minutes or 30,
                    "difficulty_level": user.difficulty_level or "beginner",
                    "learning_style": user.learning_style or "visual",
                }
            except Exception as e:
                logger.warning(f"Error querying user from database: {e}")
                # Fall through to minimal user data
                user_data = None
        
        if not user_data:
            # No database available - return minimal user data
            user_data = {
                "id": user_id,
                "email": current_user.get("email", ""),
                "username": current_user.get("username", ""),
                "full_name": current_user.get("full_name", ""),
                "avatar_url": None,
                "streak_days": 0,
                "total_study_time": 0,
                "daily_goal_minutes": 30,
                "difficulty_level": "beginner",
                "learning_style": "visual",
            }
    
    # Create a user-like object for compatibility with existing code
    class UserProxy:
        def __init__(self, data):
            self.id = data.get("id")
            self.email = data.get("email")
            self.username = data.get("username")
            self.full_name = data.get("full_name")
            self.avatar_url = data.get("avatar_url")
            self.streak_days = data.get("streak_days", 0)
            self.total_study_time = data.get("total_study_time", 0)
            self.daily_goal_minutes = data.get("daily_goal_minutes", 30)
            self.difficulty_level = data.get("difficulty_level", "beginner")
            self.learning_style = data.get("learning_style", "visual")
    
    user = UserProxy(user_data)
    
    # Initialize default values for when database is not available
    enrolled_courses = []
    recent_sessions = []
    recent_achievements = []
    active_chats = []
    today_study_time = 0
    week_study_time = 0
    completed_courses = 0
    
    # Get data from database if available
    if db is not None:
        try:
            # Get enrolled courses
            enrolled_courses = db.query(Course, Enrollment).join(
                Enrollment, Course.id == Enrollment.course_id
            ).filter(
                Enrollment.user_id == user_id,
                Enrollment.is_completed == False
            ).order_by(desc(Enrollment.enrolled_at)).limit(5).all()
            
            # Get recent study sessions
            recent_sessions = db.query(StudySession).filter(
                StudySession.user_id == user_id
            ).order_by(desc(StudySession.started_at)).limit(5).all()
            
            # Get achievements
            recent_achievements = db.query(Achievement).filter(
                Achievement.user_id == user_id
            ).order_by(desc(Achievement.earned_at)).limit(3).all()
            
            # Get active chat sessions
            active_chats = db.query(ChatSession).filter(
                ChatSession.user_id == user_id,
                ChatSession.is_active == True
            ).order_by(desc(ChatSession.updated_at)).limit(3).all()
            
            # Calculate study statistics
            today = datetime.utcnow().date()
            week_ago = today - timedelta(days=7)
            
            # Today's study time
            today_study_time = db.query(func.sum(StudySession.duration_minutes)).filter(
                StudySession.user_id == user_id,
                func.date(StudySession.started_at) == today
            ).scalar() or 0
            
            # This week's study time
            week_study_time = db.query(func.sum(StudySession.duration_minutes)).filter(
                StudySession.user_id == user_id,
                func.date(StudySession.started_at) >= week_ago
            ).scalar() or 0
            
            # Total completed courses
            completed_courses = db.query(func.count(Enrollment.id)).filter(
                Enrollment.user_id == user_id,
                Enrollment.is_completed == True
            ).scalar() or 0
        except Exception as e:
            logger.warning(f"Error querying database for dashboard: {e}")
            # Continue with empty data
    
    # Current streak
    current_streak = user.streak_days
    
    # Get recommendations using hybrid algorithm
    recommendations_data = []
    algorithm_info = {
        "hybrid_algorithm_used": False,
        "content_filtering_used": False,
        "decision_tree_used": False,
    }
    learning_path = {}
    
    # Get recommendations if database is available
    if db is not None:
        try:
            # Get all published courses for recommendations
            all_courses_for_recs = db.query(Course).filter(Course.is_published == True).all()
            
            # Get user's enrolled courses
            enrolled_courses_list = db.query(Course).join(
                Enrollment, Course.id == Enrollment.course_id
            ).filter(Enrollment.user_id == user_id).all()
            
            enrolled_categories_list = list(set([c.category for c in enrolled_courses_list if c.category]))
            enrolled_course_ids_list = [c.id for c in enrolled_courses_list]
            
            # Build user profile for content filtering
            user_profile_dash = {
                'difficulty_level': user.difficulty_level or 'beginner',
                'preferred_categories': enrolled_categories_list or ['general'],
                'interests': enrolled_categories_list,
                'topics_studied': [s.lesson_id for s in recent_sessions if hasattr(s, 'lesson_id') and s.lesson_id],
                'preferred_duration_minutes': 60,
                'enrolled_course_ids': enrolled_course_ids_list,
            }
            
            # Get user performance for decision tree
            try:
                perf_analysis = student_analytics_service.analyze_student_performance(user_id)
                user_perf_dash = {
                    'current_level': user.difficulty_level or 'beginner',
                    'completion_rate': perf_analysis.get('overall_stats', {}).get('completion_rate', 0.0),
                    'total_sessions': perf_analysis.get('overall_stats', {}).get('total_sessions', 0),
                    'topic_mastery': perf_analysis.get('topic_mastery', {}),
                    'weaknesses': perf_analysis.get('weaknesses', []),
                    'learning_pace': perf_analysis.get('learning_pace', {}),
                    'recent_sessions': recent_sessions[-10:] if len(recent_sessions) > 10 else recent_sessions,
                }
            except Exception:
                user_perf_dash = {
                    'current_level': user.difficulty_level or 'beginner',
                    'completion_rate': 0.5,
                    'total_sessions': len(recent_sessions),
                    'topic_mastery': {},
                    'weaknesses': [],
                    'learning_pace': {'pace': 'moderate'},
                    'recent_sessions': recent_sessions,
                }
            
            # Get recommendations using hybrid algorithm
            available_courses_dash = [
                {
                    'id': str(c.id),
                    'title': c.title,
                    'description': c.description or '',
                    'category': c.category or 'general',
                    'difficulty_level': c.difficulty_level or 'beginner',
                    'estimated_duration': c.estimated_duration or 60,
                    'thumbnail_url': c.thumbnail_url,
                    'tags': c.tags if hasattr(c, 'tags') and c.tags else [],
                    'is_free': getattr(c, 'is_free', True),
                    'price': getattr(c, 'price', 0),
                }
                for c in all_courses_for_recs
                if str(c.id) not in [str(cid) for cid in enrolled_course_ids_list]
            ]
            
            if available_courses_dash:
                hybrid_recs = recommendation_service.get_hybrid_recommendations(
                    user_id=user_id,
                    user_profile=user_profile_dash,
                    user_performance=user_perf_dash,
                    available_courses=available_courses_dash,
                    top_n=6
                )
                
                # Format recommendations for frontend
                for rec in hybrid_recs.get('recommendations', [])[:6]:
                    course_id = rec.get('course_id')
                    if course_id:
                        course = db.query(Course).filter(
                            (Course.id == course_id) | (Course.id == str(course_id))
                        ).first()
                        if course:
                            recommendations_data.append({
                                'id': course.id,
                                'title': rec.get('course_title', course.title),
                                'description': rec.get('course_description', course.description),
                                'category': rec.get('category', course.category),
                                'difficulty_level': rec.get('difficulty_level', course.difficulty_level),
                                'estimated_duration': rec.get('estimated_duration', course.estimated_duration),
                                'thumbnail_url': rec.get('thumbnail_url', course.thumbnail_url),
                                'recommendation_score': rec.get('hybrid_score', 0),
                                'recommendation_reason': rec.get('recommendation_reason', ''),
                                'is_free': getattr(course, 'is_free', True),
                                'price': getattr(course, 'price', 0),
                            })
                
                # Set algorithm info
                algo_details = hybrid_recs.get('algorithm_details', {})
                algorithm_info = {
                    'hybrid_algorithm_used': algo_details.get('content_filtering_used', False) and algo_details.get('decision_tree_used', False),
                    'content_filtering_used': algo_details.get('content_filtering_used', False),
                    'decision_tree_used': algo_details.get('decision_tree_used', False),
                }
                learning_path = hybrid_recs.get('learning_path_suggestion', {})
        except Exception as e:
            # If hybrid algorithm fails, recommendations_data remains empty
            logger.error(f"Error getting hybrid recommendations in dashboard: {e}")
    
    # Build the result dictionary
    result = {
        "user": {
            "id": user.id,
            "username": user.username,
            "full_name": user.full_name,
            "avatar_url": user.avatar_url,
            "streak_days": current_streak,
            "total_study_time": user.total_study_time,
            "daily_goal_minutes": user.daily_goal_minutes,
            "difficulty_level": user.difficulty_level
        },
        "statistics": {
            "today_study_time": today_study_time,
            "week_study_time": week_study_time,
            "completed_courses": completed_courses,
            "current_streak": current_streak,
            "goal_progress": min(100, (today_study_time / user.daily_goal_minutes) * 100) if user.daily_goal_minutes > 0 else 0
        },
        "enrolled_courses": [
            {
                "id": course.id,
                "title": course.title,
                "description": course.description,
                "thumbnail_url": course.thumbnail_url,
                "progress_percentage": enrollment.progress_percentage,
                "difficulty_level": course.difficulty_level,
                "estimated_duration": course.estimated_duration
            }
            for course, enrollment in enrolled_courses
        ],
        "recent_sessions": [
            {
                "id": session.id,
                "course_id": session.course_id,
                "lesson_id": session.lesson_id,
                "duration_minutes": session.duration_minutes,
                "session_type": session.session_type,
                "started_at": session.started_at,
                "notes": session.notes
            }
            for session in recent_sessions
        ],
        "achievements": [
            {
                "id": achievement.id,
                "title": achievement.title,
                "description": achievement.description,
                "icon_url": achievement.icon_url,
                "points": achievement.points,
                "earned_at": achievement.earned_at
            }
            for achievement in recent_achievements
        ],
        "active_chats": [
            {
                "id": chat.id,
                "title": chat.title,
                "course_id": chat.course_id,
                "lesson_id": chat.lesson_id,
                "updated_at": chat.updated_at
            }
            for chat in active_chats
        ],
        "recommendations": recommendations_data,
        "algorithm_info": algorithm_info,
        "learning_path": learning_path,
    }
    
    # Cache the result for 5 minutes
    cache_service.set(cache_key, result, ttl_seconds=300)
    logger.info(f"Dashboard data cached for user {user_id}")
    
    return result

@router.get("/recommendations")
async def get_recommendations(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get personalized course recommendations using hybrid algorithm (Content Filtering + Decision Tree)"""
    user_id = current_user["user_id"]
    
    # Check cache first
    from app.services.cache_service import get_recommendation_cache_key
    cache_key = get_recommendation_cache_key(user_id)
    cached_recommendations = cache_service.get(cache_key)
    
    if cached_recommendations:
        logger.info(f"Recommendations cache hit for user {user_id}")
        return cached_recommendations
    
    # Get user preferences
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    try:
        # Get all published courses
        all_courses = db.query(Course).filter(
            Course.is_published == True
        ).all()
        
        # Get user's enrolled courses and categories
        enrolled_courses = db.query(Course).join(
            Enrollment, Course.id == Enrollment.course_id
        ).filter(Enrollment.user_id == user_id).all()
        
        enrolled_categories = list(set([course.category for course in enrolled_courses if course.category]))
        enrolled_course_ids = [course.id for course in enrolled_courses]
        
        # Get user's study sessions for analytics
        study_sessions = db.query(StudySession).filter(
            StudySession.user_id == user_id
        ).all()
        
        # Build user profile for content filtering
        user_profile = {
            'difficulty_level': user.difficulty_level or 'beginner',
            'preferred_categories': enrolled_categories or ['general'],
            'interests': enrolled_categories,  # Use enrolled categories as interests
            'topics_studied': [session.lesson_id for session in study_sessions if session.lesson_id],
            'preferred_duration_minutes': 60,  # Default, can be calculated from sessions
            'enrolled_course_ids': enrolled_course_ids,
        }
        
        # Get user performance data for decision tree
        try:
            performance_analysis = student_analytics_service.analyze_student_performance(user_id)
            
            # Build user performance dict
            user_performance = {
                'current_level': user.difficulty_level or 'beginner',
                'completion_rate': performance_analysis.get('overall_stats', {}).get('completion_rate', 0.0),
                'total_sessions': performance_analysis.get('overall_stats', {}).get('total_sessions', 0),
                'topic_mastery': performance_analysis.get('topic_mastery', {}),
                'weaknesses': performance_analysis.get('weaknesses', []),
                'learning_pace': performance_analysis.get('learning_pace', {}),
                'recent_sessions': study_sessions[-10:] if len(study_sessions) > 10 else study_sessions,
            }
        except Exception as e:
            # Fallback if analytics not available
            user_performance = {
                'current_level': user.difficulty_level or 'beginner',
                'completion_rate': 0.5,
                'total_sessions': len(study_sessions),
                'topic_mastery': {},
                'weaknesses': [],
                'learning_pace': {'pace': 'moderate'},
                'recent_sessions': study_sessions[-10:] if len(study_sessions) > 10 else study_sessions,
            }
        
        # Convert courses to dict format for recommendation service
        enrolled_course_ids_str = [str(cid) for cid in enrolled_course_ids]
        available_courses = [
            {
                'id': str(course.id),
                'title': course.title,
                'description': course.description or '',
                'category': course.category or 'general',
                'difficulty_level': course.difficulty_level or 'beginner',
                'estimated_duration': course.estimated_duration or 60,
                'thumbnail_url': course.thumbnail_url,
                'tags': course.tags if hasattr(course, 'tags') and course.tags else [],
                'is_free': getattr(course, 'is_free', True),
                'price': getattr(course, 'price', 0),
            }
            for course in all_courses
            if str(course.id) not in enrolled_course_ids_str  # Exclude already enrolled courses
        ]
        
        # Get hybrid recommendations
        hybrid_result = recommendation_service.get_hybrid_recommendations(
            user_id=user_id,
            user_profile=user_profile,
            user_performance=user_performance,
            available_courses=available_courses,
            top_n=10
        )
        
        # Get trending courses (most enrolled) as fallback/supplement
        trending_courses = db.query(
            Course, func.count(Enrollment.id).label('enrollment_count')
        ).join(
            Enrollment, Course.id == Enrollment.course_id
        ).filter(
            Course.is_published == True
        ).group_by(Course.id).order_by(
            desc('enrollment_count')
        ).limit(4).all()
        
        # Format recommendations
        recommended_courses = []
        for rec in hybrid_result.get('recommendations', []):
            # Find the course in database to get full details
            course_id = rec.get('course_id')
            if course_id:
                # Try to find course by ID (handle both string and UUID)
                course = db.query(Course).filter(
                    (Course.id == course_id) | (Course.id == str(course_id))
                ).first()
                if course:
                    recommended_courses.append({
                        "id": course.id,
                        "title": course.title,
                        "description": course.description,
                        "thumbnail_url": course.thumbnail_url,
                        "difficulty_level": course.difficulty_level,
                        "estimated_duration": course.estimated_duration,
                        "category": course.category,
                        "is_free": getattr(course, 'is_free', True),
                        "price": getattr(course, 'price', 0),
                        "recommendation_score": round(rec.get('hybrid_score', 0), 2),
                        "recommendation_reason": rec.get('recommendation_reason', ''),
                    })
        
        # If no recommendations from hybrid algorithm, fall back to simple filtering
        if not recommended_courses:
            enrolled_category_list = enrolled_categories or ['general']
            fallback_courses = db.query(Course).filter(
                Course.is_published == True,
                Course.difficulty_level == user.difficulty_level,
                Course.category.in_(enrolled_category_list + ["general"]),
                ~Course.id.in_(enrolled_course_ids)
            ).order_by(desc(Course.created_at)).limit(6).all()
            
            recommended_courses = [
                {
                    "id": course.id,
                    "title": course.title,
                    "description": course.description,
                    "thumbnail_url": course.thumbnail_url,
                    "difficulty_level": course.difficulty_level,
                    "estimated_duration": course.estimated_duration,
                    "category": course.category,
                    "is_free": getattr(course, 'is_free', True),
                    "price": getattr(course, 'price', 0),
                    "recommendation_score": 0.5,
                    "recommendation_reason": "Based on your preferences",
                }
                for course in fallback_courses
            ]
        
        result = {
            "recommended_courses": recommended_courses,
            "trending_courses": [
                {
                    "id": course.id,
                    "title": course.title,
                    "description": course.description,
                    "thumbnail_url": course.thumbnail_url,
                    "difficulty_level": course.difficulty_level,
                    "estimated_duration": course.estimated_duration,
                    "category": course.category,
                    "is_free": getattr(course, 'is_free', True),
                    "price": getattr(course, 'price', 0),
                    "enrollment_count": enrollment_count
                }
                for course, enrollment_count in trending_courses
            ],
            "algorithm_info": {
                "hybrid_algorithm_used": True,
                "content_filtering_used": hybrid_result.get('algorithm_details', {}).get('content_filtering_used', False),
                "decision_tree_used": hybrid_result.get('algorithm_details', {}).get('decision_tree_used', False),
                "learning_path": hybrid_result.get('learning_path_suggestion', {}),
            }
        }
        
        # Cache the result for 5 minutes
        cache_service.set(cache_key, result, ttl_seconds=300)
        logger.info(f"Recommendations cached for user {user_id}")
        
        return result
        
    except Exception as e:
        # Fallback to simple recommendations if hybrid algorithm fails
        enrolled_categories = db.query(Course.category).join(
            Enrollment, Course.id == Enrollment.course_id
        ).filter(Enrollment.user_id == user_id).distinct().all()
        
        enrolled_category_list = [cat[0] for cat in enrolled_categories] if enrolled_categories else ['general']
        
        recommended_courses = db.query(Course).filter(
            Course.is_published == True,
            Course.difficulty_level == user.difficulty_level,
            Course.category.in_(enrolled_category_list + ["general"])
        ).order_by(desc(Course.created_at)).limit(6).all()
        
        trending_courses = db.query(
            Course, func.count(Enrollment.id).label('enrollment_count')
        ).join(
            Enrollment, Course.id == Enrollment.course_id
        ).filter(
            Course.is_published == True
        ).group_by(Course.id).order_by(
            desc('enrollment_count')
        ).limit(4).all()
        
        return {
            "recommended_courses": [
                {
                    "id": course.id,
                    "title": course.title,
                    "description": course.description,
                    "thumbnail_url": course.thumbnail_url,
                    "difficulty_level": course.difficulty_level,
                    "estimated_duration": course.estimated_duration,
                    "category": course.category,
                    "is_free": getattr(course, 'is_free', True),
                    "price": getattr(course, 'price', 0),
                    "recommendation_score": 0.5,
                    "recommendation_reason": "Based on your preferences",
                }
                for course in recommended_courses
            ],
            "trending_courses": [
                {
                    "id": course.id,
                    "title": course.title,
                    "description": course.description,
                    "thumbnail_url": course.thumbnail_url,
                    "difficulty_level": course.difficulty_level,
                    "estimated_duration": course.estimated_duration,
                    "category": course.category,
                    "is_free": getattr(course, 'is_free', True),
                    "price": getattr(course, 'price', 0),
                    "enrollment_count": enrollment_count
                }
                for course, enrollment_count in trending_courses
            ],
            "algorithm_info": {
                "hybrid_algorithm_used": False,
                "error": str(e),
            }
        }

@router.get("/stats")
async def get_user_stats(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get detailed user statistics"""
    user_id = current_user["user_id"]
    
    # Get user info
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Calculate various statistics
    total_study_time = user.total_study_time
    current_streak = user.streak_days
    
    # Study time by day (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    daily_study_time = []
    
    for i in range(7):
        day = (datetime.utcnow() - timedelta(days=i)).date()
        day_study_time = db.query(func.sum(StudySession.duration_minutes)).filter(
            StudySession.user_id == user_id,
            func.date(StudySession.started_at) == day
        ).scalar() or 0
        
        daily_study_time.append({
            "date": day.isoformat(),
            "study_time": day_study_time
        })
    
    # Course completion rate
    total_enrollments = db.query(func.count(Enrollment.id)).filter(
        Enrollment.user_id == user_id
    ).scalar() or 0
    
    completed_enrollments = db.query(func.count(Enrollment.id)).filter(
        Enrollment.user_id == user_id,
        Enrollment.is_completed == True
    ).scalar() or 0
    
    completion_rate = (completed_enrollments / total_enrollments * 100) if total_enrollments > 0 else 0
    
    # Favorite categories
    favorite_categories = db.query(
        Course.category, func.count(Enrollment.id).label('count')
    ).join(
        Enrollment, Course.id == Enrollment.course_id
    ).filter(
        Enrollment.user_id == user_id
    ).group_by(Course.category).order_by(
        desc('count')
    ).limit(5).all()
    
    return {
        "total_study_time": total_study_time,
        "current_streak": current_streak,
        "daily_study_time": daily_study_time,
        "completion_rate": completion_rate,
        "total_courses": total_enrollments,
        "completed_courses": completed_enrollments,
        "favorite_categories": [
            {"category": cat, "count": count}
            for cat, count in favorite_categories
        ]
    }





