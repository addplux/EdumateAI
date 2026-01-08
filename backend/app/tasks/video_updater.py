"""
Scheduled Task for Monthly Video Updates
Runs on the 1st of every month to update course videos from YouTube
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from app.core.database import SessionLocal
from app.services.youtube_service import YouTubeService
from app.services.video_update_service import VideoUpdateService
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)


class VideoUpdaterTask:
    """Background task to update videos monthly"""
    
    def __init__(self):
        """Initialize the video updater task"""
        self.scheduler = BackgroundScheduler()
        self.youtube_service = None
        self._initialize_youtube_service()
    
    def _initialize_youtube_service(self):
        """Initialize YouTube service with API key"""
        try:
            if settings.YOUTUBE_API_KEY and settings.YOUTUBE_API_KEY != "your_youtube_api_key_here":
                self.youtube_service = YouTubeService(settings.YOUTUBE_API_KEY)
                logger.info("✅ YouTube service initialized")
            else:
                logger.warning("⚠️ YouTube API key not configured")
        except Exception as e:
            logger.error(f"❌ Failed to initialize YouTube service: {e}")
    
    def start(self):
        """Start the scheduled task"""
        if not self.youtube_service:
            logger.warning("⚠️ YouTube service not available, video updater not started")
            return
        
        try:
            # Run on 1st of every month at 2 AM
            self.scheduler.add_job(
                self.update_videos,
                trigger=CronTrigger(day=1, hour=2, minute=0),
                id='monthly_video_update',
                name='Update YouTube Programming Videos',
                replace_existing=True
            )
            
            self.scheduler.start()
            logger.info("📅 Video updater task started (runs monthly on 1st at 2 AM)")
        except Exception as e:
            logger.error(f"❌ Failed to start video updater task: {e}")
    
    def update_videos(self):
        """Update all course videos"""
        logger.info("🔄 Starting monthly video update...")
        
        if not self.youtube_service:
            logger.error("❌ YouTube service not available")
            return
        
        db = SessionLocal()
        try:
            update_service = VideoUpdateService(db, self.youtube_service)
            results = update_service.update_all_courses()
            
            # Log results
            successful = sum(1 for r in results if r['success'])
            total_updated = sum(r['updated_count'] for r in results)
            
            logger.info(f"✅ Monthly video update completed: {successful}/{len(results)} courses, {total_updated} videos updated")
            
            # Log individual results
            for result in results:
                if result['success']:
                    logger.info(f"  ✅ {result['message']}")
                else:
                    logger.warning(f"  ⚠️ {result['message']}")
                    
        except Exception as e:
            logger.error(f"❌ Video update failed: {e}")
        finally:
            db.close()
    
    def update_now(self):
        """Manually trigger video update (for testing)"""
        logger.info("🔄 Manual video update triggered")
        self.update_videos()
    
    def stop(self):
        """Stop the scheduled task"""
        try:
            self.scheduler.shutdown()
            logger.info("Video updater task stopped")
        except Exception as e:
            logger.error(f"Error stopping video updater: {e}")


# Global instance
video_updater = VideoUpdaterTask()
