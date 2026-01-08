"""
Video Update Service
Manages automatic updating of course videos from YouTube
"""

from sqlalchemy.orm import Session
from app.models.course import Course, Lesson
from app.services.youtube_service import YouTubeService
from datetime import datetime
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class VideoUpdateService:
    """Service for updating course videos monthly"""
    
    def __init__(self, db: Session, youtube_service: YouTubeService):
        """
        Initialize video update service
        
        Args:
            db: Database session
            youtube_service: YouTube service instance
        """
        self.db = db
        self.youtube = youtube_service
    
    def update_course_videos(
        self,
        course_id: str,
        topic: str,
        min_views: int = 5000,
        min_likes: int = 100
    ) -> Dict:
        """
        Update videos for a specific course
        
        Args:
            course_id: Course ID to update
            topic: Programming topic to search for
            min_views: Minimum view count for quality filter
            min_likes: Minimum like count for quality filter
            
        Returns:
            Dictionary with update results
        """
        logger.info(f"🔄 Updating videos for course {course_id} (topic: {topic})")
        
        # Fetch latest videos from YouTube
        videos = self.youtube.search_programming_videos(
            topic=topic,
            max_results=20
        )
        
        if not videos:
            logger.warning(f"⚠️ No videos found for topic: {topic}")
            return {
                'success': False,
                'message': f'No videos found for {topic}',
                'updated_count': 0
            }
        
        # Filter for quality
        quality_videos = self.youtube.filter_quality_videos(
            videos,
            min_views=min_views,
            min_likes=min_likes
        )
        
        if not quality_videos:
            logger.warning(f"⚠️ No quality videos found for {topic} (min views: {min_views}, min likes: {min_likes})")
            return {
                'success': False,
                'message': f'No quality videos found for {topic}',
                'updated_count': 0
            }
        
        # Get course lessons
        course = self.db.query(Course).filter(Course.id == course_id).first()
        if not course:
            logger.error(f"❌ Course {course_id} not found")
            return {
                'success': False,
                'message': f'Course {course_id} not found',
                'updated_count': 0
            }
        
        lessons = self.db.query(Lesson).filter(
            Lesson.course_id == course_id,
            Lesson.type == 'video'  # Only update video lessons
        ).all()
        
        if not lessons:
            logger.warning(f"⚠️ No video lessons found for course {course_id}")
            return {
                'success': False,
                'message': f'No video lessons in course {course_id}',
                'updated_count': 0
            }
        
        # Update lessons with new videos
        updated_count = 0
        for i, lesson in enumerate(lessons[:len(quality_videos)]):
            new_video = quality_videos[i]
            
            # Archive old video info
            if lesson.video_url:
                lesson.archived_video_id = lesson.video_url
                lesson.archived_video_title = lesson.video_title
                lesson.archived_at = datetime.utcnow()
            
            # Update with new video
            lesson.video_url = new_video['embed_url']
            lesson.video_id = new_video['video_id']
            lesson.video_title = new_video['title']
            lesson.video_description = new_video['description']
            lesson.video_thumbnail = new_video['thumbnail']
            lesson.video_duration = new_video['duration']
            lesson.video_channel = new_video['channel']
            lesson.video_view_count = new_video['view_count']
            lesson.video_like_count = new_video['like_count']
            lesson.updated_at = datetime.utcnow()
            
            updated_count += 1
            logger.info(f"✅ Updated lesson '{lesson.title}' with video: {new_video['title'][:50]}...")
        
        self.db.commit()
        
        logger.info(f"✅ Successfully updated {updated_count} lessons for course {course_id}")
        
        return {
            'success': True,
            'message': f'Updated {updated_count} videos for {course.title}',
            'updated_count': updated_count,
            'course_id': course_id,
            'topic': topic
        }
    
    def update_all_courses(self) -> List[Dict]:
        """
        Update videos for all programming courses
        
        Returns:
            List of update results for each course
        """
        logger.info("🔄 Starting update for all courses...")
        
        # Define course topics
        course_topics = {
            '1': 'JavaScript',
            '2': 'React Native',
            # Add more courses as needed
        }
        
        results = []
        for course_id, topic in course_topics.items():
            try:
                result = self.update_course_videos(course_id, topic)
                results.append(result)
            except Exception as e:
                logger.error(f"❌ Error updating course {course_id}: {e}")
                results.append({
                    'success': False,
                    'message': str(e),
                    'course_id': course_id,
                    'topic': topic,
                    'updated_count': 0
                })
        
        successful = sum(1 for r in results if r['success'])
        total_updated = sum(r['updated_count'] for r in results)
        
        logger.info(f"✅ Update complete: {successful}/{len(course_topics)} courses, {total_updated} videos updated")
        
        return results
    
    def get_update_summary(self) -> Dict:
        """
        Get summary of last video update
        
        Returns:
            Dictionary with update statistics
        """
        try:
            # Get lessons with archived videos (recently updated)
            recent_updates = self.db.query(Lesson).filter(
                Lesson.archived_at.isnot(None)
            ).order_by(Lesson.updated_at.desc()).limit(10).all()
            
            return {
                'recent_updates_count': len(recent_updates),
                'recent_updates': [
                    {
                        'lesson_id': lesson.id,
                        'lesson_title': lesson.title,
                        'new_video_title': lesson.video_title,
                        'updated_at': lesson.updated_at.isoformat() if lesson.updated_at else None
                    }
                    for lesson in recent_updates
                ]
            }
        except Exception as e:
            logger.error(f"Error getting update summary: {e}")
            return {
                'recent_updates_count': 0,
                'recent_updates': []
            }
