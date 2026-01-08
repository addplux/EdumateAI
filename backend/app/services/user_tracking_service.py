"""
Comprehensive User Tracking Service
Tracks all user activities and progress in Supabase
"""

import logging
from typing import Dict, Optional, List, Any
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func, and_, desc
from app.models.progress import UserActivity, StudySession, Achievement, Enrollment
from app.models.user import User

logger = logging.getLogger(__name__)


class UserTrackingService:
    """Service for tracking all user activities and progress"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def track_activity(
        self,
        user_id: str,
        activity_type: str,
        activity_data: Optional[Dict[str, Any]] = None,
        course_id: Optional[str] = None,
        lesson_id: Optional[str] = None
    ) -> UserActivity:
        """Track a user activity"""
        try:
            activity = UserActivity(
                user_id=user_id,
                activity_type=activity_type,
                activity_data=activity_data or {},
                course_id=course_id,
                lesson_id=lesson_id
            )
            
            self.db.add(activity)
            self.db.commit()
            self.db.refresh(activity)
            
            logger.info(f"Tracked activity: {activity_type} for user {user_id}")
            return activity
            
        except Exception as e:
            logger.error(f"Error tracking activity: {e}")
            self.db.rollback()
            raise
    
    def track_video_watch(
        self,
        user_id: str,
        video_id: str,
        course_id: Optional[str] = None,
        lesson_id: Optional[str] = None,
        duration: Optional[float] = None
    ):
        """Track video watching activity"""
        return self.track_activity(
            user_id=user_id,
            activity_type="video_watch",
            activity_data={
                "video_id": video_id,
                "duration": duration
            },
            course_id=course_id,
            lesson_id=lesson_id
        )
    
    def track_quiz_take(
        self,
        user_id: str,
        quiz_id: str,
        score: Optional[float] = None,
        course_id: Optional[str] = None,
        lesson_id: Optional[str] = None
    ):
        """Track quiz taking activity"""
        return self.track_activity(
            user_id=user_id,
            activity_type="quiz_take",
            activity_data={
                "quiz_id": quiz_id,
                "score": score
            },
            course_id=course_id,
            lesson_id=lesson_id
        )
    
    def track_lesson_complete(
        self,
        user_id: str,
        lesson_id: str,
        course_id: Optional[str] = None,
        time_spent: Optional[int] = None
    ):
        """Track lesson completion"""
        return self.track_activity(
            user_id=user_id,
            activity_type="lesson_complete",
            activity_data={
                "time_spent": time_spent
            },
            course_id=course_id,
            lesson_id=lesson_id
        )
    
    def track_course_enroll(
        self,
        user_id: str,
        course_id: str
    ):
        """Track course enrollment"""
        return self.track_activity(
            user_id=user_id,
            activity_type="course_enroll",
            activity_data={},
            course_id=course_id
        )
    
    def track_tutor_chat(
        self,
        user_id: str,
        message_count: Optional[int] = None,
        difficulty_level: Optional[str] = None
    ):
        """Track tutor chat activity"""
        return self.track_activity(
            user_id=user_id,
            activity_type="tutor_chat",
            activity_data={
                "message_count": message_count,
                "difficulty_level": difficulty_level
            }
        )
    
    def get_user_activities(
        self,
        user_id: str,
        activity_type: Optional[str] = None,
        limit: int = 50,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get user activities"""
        try:
            query = self.db.query(UserActivity).filter(
                UserActivity.user_id == user_id
            )
            
            if activity_type:
                query = query.filter(UserActivity.activity_type == activity_type)
            
            activities = query.order_by(desc(UserActivity.created_at)).limit(limit).offset(offset).all()
            
            return [
                {
                    "id": activity.id,
                    "activity_type": activity.activity_type,
                    "activity_data": activity.activity_data,
                    "course_id": activity.course_id,
                    "lesson_id": activity.lesson_id,
                    "created_at": activity.created_at.isoformat() if activity.created_at else None
                }
                for activity in activities
            ]
            
        except Exception as e:
            logger.error(f"Error getting user activities: {e}")
            return []
    
    def get_activity_stats(
        self,
        user_id: str,
        days: int = 30
    ) -> Dict[str, Any]:
        """Get activity statistics for a user"""
        try:
            from datetime import timedelta
            
            start_date = datetime.utcnow() - timedelta(days=days)
            
            # Count activities by type
            activity_counts = self.db.query(
                UserActivity.activity_type,
                func.count(UserActivity.id).label('count')
            ).filter(
                and_(
                    UserActivity.user_id == user_id,
                    UserActivity.created_at >= start_date
                )
            ).group_by(UserActivity.activity_type).all()
            
            stats = {
                "total_activities": sum(count for _, count in activity_counts),
                "by_type": {activity_type: count for activity_type, count in activity_counts},
                "period_days": days
            }
            
            return stats
            
        except Exception as e:
            logger.error(f"Error getting activity stats: {e}")
            return {
                "total_activities": 0,
                "by_type": {},
                "period_days": days
            }
    
    def update_user_study_time(self, user_id: str, minutes: int):
        """Update user's total study time"""
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if user:
                user.total_study_time = (user.total_study_time or 0) + minutes
                self.db.commit()
                logger.info(f"Updated study time for user {user_id}: +{minutes} minutes")
        except Exception as e:
            logger.error(f"Error updating study time: {e}")
            self.db.rollback()
    
    def update_user_streak(self, user_id: str):
        """Update user's streak days"""
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return
            
            # Check if user has activity today
            today = datetime.utcnow().date()
            today_activity = self.db.query(UserActivity).filter(
                and_(
                    UserActivity.user_id == user_id,
                    func.date(UserActivity.created_at) == today
                )
            ).first()
            
            if today_activity:
                # Check last activity date
                last_activity = self.db.query(
                    func.max(func.date(UserActivity.created_at))
                ).filter(
                    UserActivity.user_id == user_id
                ).scalar()
                
                if last_activity:
                    last_date = last_activity if isinstance(last_activity, datetime) else datetime.strptime(str(last_activity), '%Y-%m-%d').date()
                    days_diff = (today - last_date).days
                    
                    if days_diff == 1:
                        # Consecutive day
                        user.streak_days = (user.streak_days or 0) + 1
                    elif days_diff > 1:
                        # Streak broken
                        user.streak_days = 1
                    # If days_diff == 0, same day, don't change streak
                else:
                    # First activity
                    user.streak_days = 1
                
                self.db.commit()
                logger.info(f"Updated streak for user {user_id}: {user.streak_days} days")
                
        except Exception as e:
            logger.error(f"Error updating streak: {e}")
            self.db.rollback()

