"""
Database-based Video Progress Tracking Service
Stores video progress in Supabase database instead of JSON files
"""

import logging
from typing import Dict, Optional, List
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from app.models.progress import VideoProgress
from app.models.user import User
from app.models.course import Course
from app.models.course import Lesson

logger = logging.getLogger(__name__)


class DatabaseVideoProgressService:
    """Video progress service using Supabase database with Local DB fallback"""
    
    def __init__(self, db: Session, local_db: Optional[Session] = None):
        self.db = db
        self.local_db = local_db
    
    def _get_session(self, user_id: str) -> Session:
        """Get the appropriate database session"""
        # 1. Anonymous users (IP-based or legacy) always go to local DB
        if user_id == "anonymous" or user_id.startswith("anon_"):
            if self.local_db:
                return self.local_db
            logger.warning("Anonymous user but no local DB available, trying main DB")
            return self.db

        # 2. If main DB is missing, use local DB
        if self.db is None:
            if self.local_db:
                return self.local_db
            raise Exception("No database connection available")

        # 3. Default to main DB
        return self.db

    def _execute_with_fallback(self, operation, user_id: str, *args, **kwargs):
        """Execute an operation with fallback to local DB on failure"""
        session = self._get_session(user_id)
        
        try:
            return operation(session, *args, **kwargs)
        except Exception as e:
            # If we were using main DB and it failed, try local DB
            if session == self.db and self.local_db:
                logger.warning(f"⚠️ Main DB failed, falling back to local DB: {e}")
                try:
                    return operation(self.local_db, *args, **kwargs)
                except Exception as local_e:
                    logger.error(f"❌ Local DB also failed: {local_e}")
                    raise local_e
            raise e

    def _ensure_anonymous_user_exists(self, session: Session, user_id: str, ip_address: Optional[str] = None):
        """
        Create anonymous user if doesn't exist.
        
        Args:
            session: Database session
            user_id: User ID (should start with 'anon_' for anonymous users)
            ip_address: Client IP address for display name
        """
        # Only for anonymous users
        if not (user_id == "anonymous" or user_id.startswith("anon_")):
            return
        
        # Check if user already exists
        existing_user = session.query(User).filter(User.id == user_id).first()
        if existing_user:
            return  # User already exists
        
        # Create new anonymous user
        display_ip = ip_address or user_id.replace("anon_", "").replace("_", ".")
        
        new_user = User(
            id=user_id,
            email=f"{user_id}@anonymous.local",
            username=user_id,
            full_name=f"Anonymous ({display_ip})",
            is_active=True,
            is_premium=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            last_login=datetime.utcnow()
        )
        
        try:
            session.add(new_user)
            session.commit()
            logger.info(f"✅ Created anonymous user: {user_id} (IP: {display_ip})")
        except Exception as e:
            session.rollback()
            logger.warning(f"⚠️ Failed to create anonymous user {user_id}: {e}")
            # Don't raise - user might have been created by another request

    def update_video_progress(
        self,
        user_id: str,
        video_id: str,
        course_id: Optional[str] = None,
        lesson_id: Optional[str] = None,
        watched_percentage: float = 0.0,
        current_time: float = 0.0,
        total_duration: float = 0.0,
        ip_address: Optional[str] = None
    ) -> Dict:
        """Update or create video progress for a user"""
        def _op(session):
            # Ensure anonymous user exists before tracking progress
            if ip_address:
                self._ensure_anonymous_user_exists(session, user_id, ip_address)
            
            # Find existing progress
            video_progress = session.query(VideoProgress).filter(
                and_(
                    VideoProgress.user_id == user_id,
                    VideoProgress.video_id == video_id,
                    VideoProgress.course_id == course_id if course_id else True
                )
            ).first()
            
            if video_progress:
                # Update existing progress
                video_progress.watched_percentage = min(100, max(0, watched_percentage))
                video_progress.current_time = current_time
                if total_duration > 0:
                    video_progress.total_duration = total_duration
                video_progress.last_watched_at = datetime.utcnow()
                video_progress.watch_count += 1
                
                # Mark as completed if >= 90%
                if watched_percentage >= 90 and not video_progress.is_completed:
                    video_progress.is_completed = True
                    video_progress.completed_at = datetime.utcnow()
            else:
                # Create new progress record
                video_progress = VideoProgress(
                    user_id=user_id,
                    video_id=video_id,
                    course_id=course_id,
                    lesson_id=lesson_id,
                    watched_percentage=min(100, max(0, watched_percentage)),
                    current_time=current_time,
                    total_duration=total_duration,
                    is_completed=watched_percentage >= 90,
                    last_watched_at=datetime.utcnow(),
                    started_at=datetime.utcnow(),
                    watch_count=1
                )
                if watched_percentage >= 90:
                    video_progress.completed_at = datetime.utcnow()
                
                session.add(video_progress)
            
            session.commit()
            session.refresh(video_progress)
            
            # Update course progress if course_id provided
            if course_id:
                self._update_course_progress(session, user_id, course_id)
            
            return {
                'video_id': video_id,
                'watched_percentage': video_progress.watched_percentage,
                'completed': video_progress.is_completed,
                'current_time': video_progress.current_time,
                'total_duration': video_progress.total_duration
            }

        return self._execute_with_fallback(_op, user_id)
    
    def get_video_progress(
        self,
        user_id: str,
        video_id: str,
        course_id: Optional[str] = None
    ) -> Dict:
        """Get progress for a specific video"""
        def _op(session):
            video_progress = session.query(VideoProgress).filter(
                and_(
                    VideoProgress.user_id == user_id,
                    VideoProgress.video_id == video_id,
                    VideoProgress.course_id == course_id if course_id else True
                )
            ).first()
            
            if video_progress:
                return {
                    'video_id': video_id,
                    'watched_percentage': video_progress.watched_percentage,
                    'completed': video_progress.is_completed,
                    'current_time': video_progress.current_time,
                    'total_duration': video_progress.total_duration,
                    'last_watched': video_progress.last_watched_at.isoformat() if video_progress.last_watched_at else None,
                    'watch_count': video_progress.watch_count
                }
            
            return {
                'video_id': video_id,
                'watched_percentage': 0,
                'completed': False,
                'current_time': 0,
                'total_duration': 0,
                'last_watched': None,
                'watch_count': 0
            }

        return self._execute_with_fallback(_op, user_id)
    
    def get_course_progress(self, user_id: str, course_id: str) -> Dict:
        """Get overall progress for a course"""
        def _op(session):
            # Get all video progress for this course
            video_progresses = session.query(VideoProgress).filter(
                and_(
                    VideoProgress.user_id == user_id,
                    VideoProgress.course_id == course_id
                )
            ).all()
            
            if not video_progresses:
                return {
                    'progress_percentage': 0,
                    'videos_watched': 0,
                    'total_videos': 0,
                    'completed_videos': 0
                }
            
            total_videos = len(video_progresses)
            completed_videos = sum(1 for vp in video_progresses if vp.is_completed)
            total_progress = sum(vp.watched_percentage for vp in video_progresses)
            average_progress = total_progress / total_videos if total_videos > 0 else 0
            
            return {
                'progress_percentage': round(average_progress, 1),
                'videos_watched': total_videos,
                'total_videos': total_videos,
                'completed_videos': completed_videos
            }

        return self._execute_with_fallback(_op, user_id)
    
    def get_user_progress(self, user_id: str) -> Dict:
        """Get progress for all courses for a user"""
        def _op(session):
            # Get all video progress for user
            video_progresses = session.query(VideoProgress).filter(
                VideoProgress.user_id == user_id
            ).all()
            
            if not video_progresses:
                return {}
            
            # Group by course and include individual video data
            user_progress = {}
            
            for vp in video_progresses:
                course_id = vp.course_id or 'uncategorized'
                
                if course_id not in user_progress:
                    user_progress[course_id] = {
                        'course_id': course_id,
                        'videos': {}
                    }
                
                # Add individual video progress
                user_progress[course_id]['videos'][vp.video_id] = {
                    'video_id': vp.video_id,
                    'watched_percentage': vp.watched_percentage,
                    'completed': vp.is_completed,
                    'current_time': vp.current_time,
                    'total_duration': vp.total_duration,
                    'last_updated': vp.last_watched_at.isoformat() if vp.last_watched_at else None,
                    'watch_count': vp.watch_count
                }
            
            # Also add course-level summary
            for course_id in user_progress.keys():
                # We can call get_course_progress but we need to pass the session
                # So we'll duplicate the logic or extract it. 
                # For simplicity, let's just calculate it here to avoid recursion issues with _execute_with_fallback
                vps = [v for v in video_progresses if v.course_id == course_id]
                total = len(vps)
                completed = sum(1 for v in vps if v.is_completed)
                prog = sum(v.watched_percentage for v in vps) / total if total > 0 else 0
                
                user_progress[course_id]['summary'] = {
                    'progress_percentage': round(prog, 1),
                    'videos_watched': total,
                    'total_videos': total,
                    'completed_videos': completed
                }
            
            return user_progress

        return self._execute_with_fallback(_op, user_id)
    
    def mark_video_completed(self, user_id: str, video_id: str, course_id: Optional[str] = None) -> Dict:
        """Mark a video as completed"""
        return self.update_video_progress(
            user_id=user_id,
            video_id=video_id,
            course_id=course_id,
            watched_percentage=100.0
        )
    
    def reset_course_progress(self, user_id: str, course_id: str) -> bool:
        """Reset progress for a course"""
        def _op(session):
            deleted = session.query(VideoProgress).filter(
                and_(
                    VideoProgress.user_id == user_id,
                    VideoProgress.course_id == course_id
                )
            ).delete()
            
            session.commit()
            return deleted > 0

        return self._execute_with_fallback(_op, user_id)
    
    def _update_course_progress(self, session: Session, user_id: str, course_id: str):
        """Update overall course progress percentage"""
        try:
            from app.models.progress import Enrollment
            
            # Calculate progress using the SAME session
            video_progresses = session.query(VideoProgress).filter(
                and_(
                    VideoProgress.user_id == user_id,
                    VideoProgress.course_id == course_id
                )
            ).all()
            
            if not video_progresses:
                return

            total_videos = len(video_progresses)
            completed_videos = sum(1 for vp in video_progresses if vp.is_completed)
            total_progress = sum(vp.watched_percentage for vp in video_progresses)
            average_progress = total_progress / total_videos if total_videos > 0 else 0
            
            # Update enrollment progress
            enrollment = session.query(Enrollment).filter(
                and_(
                    Enrollment.user_id == user_id,
                    Enrollment.course_id == course_id
                )
            ).first()
            
            if enrollment:
                enrollment.progress_percentage = round(average_progress, 1)
                enrollment.last_accessed_at = datetime.utcnow()
                
                # Mark as completed if all videos are completed
                if completed_videos == total_videos and total_videos > 0:
                    if not enrollment.is_completed:
                        enrollment.is_completed = True
                        enrollment.completed_at = datetime.utcnow()
                
                session.commit()
                
        except Exception as e:
            logger.error(f"Error updating course progress: {e}")
            # Don't raise - this is a side effect

