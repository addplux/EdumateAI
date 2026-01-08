"""
Video Progress Tracking Service
Tracks how much of each video a student has watched
"""

import json
import os
from typing import Dict, Optional, List
from datetime import datetime

class VideoProgressService:
    def __init__(self, data_file: str = "video_progress.json"):
        self.data_file = os.path.join(os.path.dirname(__file__), '..', 'data', data_file)
        self.progress_data = self._load_progress_data()

    def _load_progress_data(self) -> Dict:
        """Load progress data from file"""
        if not os.path.exists(self.data_file):
            return {}
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}

    def _save_progress_data(self):
        """Save progress data to file"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.progress_data, f, indent=2, ensure_ascii=False)

    def update_video_progress(self, user_id: str, video_id: str, course_id: str, 
                            watched_percentage: float, total_duration: float = 0) -> Dict:
        """Update video progress for a user"""
        if user_id not in self.progress_data:
            self.progress_data[user_id] = {}
        
        if course_id not in self.progress_data[user_id]:
            self.progress_data[user_id][course_id] = {}
        
        # Update video progress
        self.progress_data[user_id][course_id][video_id] = {
            'watched_percentage': min(100, max(0, watched_percentage)),
            'total_duration': total_duration,
            'last_watched': datetime.now().isoformat(),
            'completed': watched_percentage >= 90  # Consider 90%+ as completed
        }
        
        self._save_progress_data()
        
        return {
            'video_id': video_id,
            'watched_percentage': watched_percentage,
            'completed': watched_percentage >= 90
        }

    def get_video_progress(self, user_id: str, video_id: str, course_id: str) -> Dict:
        """Get progress for a specific video"""
        if (user_id in self.progress_data and 
            course_id in self.progress_data[user_id] and 
            video_id in self.progress_data[user_id][course_id]):
            return self.progress_data[user_id][course_id][video_id]
        
        return {
            'watched_percentage': 0,
            'total_duration': 0,
            'last_watched': None,
            'completed': False
        }

    def get_course_progress(self, user_id: str, course_id: str) -> Dict:
        """Get overall progress for a course"""
        if user_id not in self.progress_data or course_id not in self.progress_data[user_id]:
            return {
                'progress_percentage': 0,
                'videos_watched': 0,
                'total_videos': 0,
                'completed_videos': 0
            }
        
        course_videos = self.progress_data[user_id][course_id]
        total_videos = len(course_videos)
        completed_videos = sum(1 for video in course_videos.values() if video.get('completed', False))
        
        if total_videos == 0:
            return {
                'progress_percentage': 0,
                'videos_watched': 0,
                'total_videos': 0,
                'completed_videos': 0
            }
        
        # Calculate average progress across all videos
        total_progress = sum(video.get('watched_percentage', 0) for video in course_videos.values())
        average_progress = total_progress / total_videos
        
        return {
            'progress_percentage': round(average_progress, 1),
            'videos_watched': total_videos,
            'total_videos': total_videos,
            'completed_videos': completed_videos
        }

    def get_user_progress(self, user_id: str) -> Dict:
        """Get progress for all courses for a user"""
        if user_id not in self.progress_data:
            return {}
        
        user_progress = {}
        for course_id, videos in self.progress_data[user_id].items():
            user_progress[course_id] = self.get_course_progress(user_id, course_id)
        
        return user_progress

    def mark_video_completed(self, user_id: str, video_id: str, course_id: str) -> Dict:
        """Mark a video as completed"""
        return self.update_video_progress(user_id, video_id, course_id, 100.0)

    def reset_course_progress(self, user_id: str, course_id: str) -> bool:
        """Reset progress for a course"""
        if user_id in self.progress_data and course_id in self.progress_data[user_id]:
            del self.progress_data[user_id][course_id]
            self._save_progress_data()
            return True
        return False

# Global instance
video_progress_service = VideoProgressService()