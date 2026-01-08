"""
YouTube Service for fetching programming tutorial videos
Uses YouTube Data API v3 to search and retrieve video information
"""

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import logging
import isodate

logger = logging.getLogger(__name__)


class YouTubeService:
    """Service for fetching programming videos from YouTube"""
    
    def __init__(self, api_key: str):
        """
        Initialize YouTube service
        
        Args:
            api_key: YouTube Data API v3 key
        """
        self.youtube = build('youtube', 'v3', developerKey=api_key)
        self.api_key = api_key
    
    def search_programming_videos(
        self,
        topic: str,
        max_results: int = 10,
        published_after: Optional[datetime] = None
    ) -> List[Dict]:
        """
        Search for programming tutorial videos
        
        Args:
            topic: Programming topic (e.g., "Python", "JavaScript")
            max_results: Number of videos to fetch
            published_after: Only fetch videos published after this date
            
        Returns:
            List of video metadata dictionaries
        """
        try:
            # Default to videos from last 3 months
            if not published_after:
                published_after = datetime.utcnow() - timedelta(days=90)
            
            # Search query
            search_query = f"{topic} programming tutorial"
            
            logger.info(f"Searching YouTube for: {search_query}")
            
            # Execute search
            search_response = self.youtube.search().list(
                q=search_query,
                part='id,snippet',
                type='video',
                maxResults=max_results,
                order='relevance',  # or 'viewCount', 'rating'
                publishedAfter=published_after.isoformat() + 'Z',
                videoDuration='medium',  # 4-20 minutes
                videoDefinition='high',
                relevanceLanguage='en',
                safeSearch='strict',
                videoEmbeddable='true'  # Only embeddable videos
            ).execute()
            
            videos = []
            for item in search_response.get('items', []):
                video_id = item['id']['videoId']
                snippet = item['snippet']
                
                # Get detailed video info
                video_details = self.get_video_details(video_id)
                
                if video_details:
                    videos.append({
                        'video_id': video_id,
                        'title': snippet['title'],
                        'description': snippet['description'],
                        'thumbnail': snippet['thumbnails']['high']['url'],
                        'channel': snippet['channelTitle'],
                        'published_at': snippet['publishedAt'],
                        'duration': video_details['duration'],
                        'view_count': video_details['view_count'],
                        'like_count': video_details['like_count'],
                        'comment_count': video_details['comment_count'],
                        'embed_url': f"https://www.youtube.com/embed/{video_id}"
                    })
            
            logger.info(f"Found {len(videos)} videos for topic: {topic}")
            return videos
            
        except HttpError as e:
            logger.error(f"YouTube API error: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error searching videos: {e}")
            return []
    
    def get_video_details(self, video_id: str) -> Optional[Dict]:
        """
        Get detailed information about a video
        
        Args:
            video_id: YouTube video ID
            
        Returns:
            Dictionary with video details or None if not found
        """
        try:
            response = self.youtube.videos().list(
                part='contentDetails,statistics',
                id=video_id
            ).execute()
            
            if not response['items']:
                return None
            
            item = response['items'][0]
            content_details = item['contentDetails']
            statistics = item['statistics']
            
            return {
                'duration': self._parse_duration(content_details['duration']),
                'view_count': int(statistics.get('viewCount', 0)),
                'like_count': int(statistics.get('likeCount', 0)),
                'comment_count': int(statistics.get('commentCount', 0))
            }
            
        except HttpError as e:
            logger.error(f"Error fetching video details for {video_id}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error fetching video details: {e}")
            return None
    
    def _parse_duration(self, duration: str) -> int:
        """
        Parse ISO 8601 duration to seconds
        
        Args:
            duration: ISO 8601 duration string (e.g., "PT15M33S")
            
        Returns:
            Duration in seconds
        """
        try:
            return int(isodate.parse_duration(duration).total_seconds())
        except Exception as e:
            logger.error(f"Error parsing duration {duration}: {e}")
            return 0
    
    def filter_quality_videos(
        self,
        videos: List[Dict],
        min_views: int = 1000,
        min_likes: int = 50
    ) -> List[Dict]:
        """
        Filter videos by quality metrics
        
        Args:
            videos: List of video dictionaries
            min_views: Minimum view count
            min_likes: Minimum like count
            
        Returns:
            Filtered list of quality videos
        """
        quality_videos = [
            video for video in videos
            if video['view_count'] >= min_views
            and video['like_count'] >= min_likes
        ]
        
        logger.info(f"Filtered {len(videos)} videos to {len(quality_videos)} quality videos")
        return quality_videos
    
    def get_trending_programming_videos(
        self,
        topic: str,
        max_results: int = 10
    ) -> List[Dict]:
        """
        Get trending programming videos for a topic
        
        Args:
            topic: Programming topic
            max_results: Number of videos to fetch
            
        Returns:
            List of trending video dictionaries
        """
        try:
            search_query = f"{topic} programming tutorial"
            
            # Search for trending videos (by view count)
            search_response = self.youtube.search().list(
                q=search_query,
                part='id,snippet',
                type='video',
                maxResults=max_results,
                order='viewCount',  # Sort by views
                publishedAfter=(datetime.utcnow() - timedelta(days=30)).isoformat() + 'Z',
                videoDuration='medium',
                videoDefinition='high',
                relevanceLanguage='en',
                safeSearch='strict',
                videoEmbeddable='true'
            ).execute()
            
            videos = []
            for item in search_response.get('items', []):
                video_id = item['id']['videoId']
                snippet = item['snippet']
                video_details = self.get_video_details(video_id)
                
                if video_details:
                    videos.append({
                        'video_id': video_id,
                        'title': snippet['title'],
                        'description': snippet['description'],
                        'thumbnail': snippet['thumbnails']['high']['url'],
                        'channel': snippet['channelTitle'],
                        'published_at': snippet['publishedAt'],
                        'duration': video_details['duration'],
                        'view_count': video_details['view_count'],
                        'like_count': video_details['like_count'],
                        'embed_url': f"https://www.youtube.com/embed/{video_id}"
                    })
            
            return videos
            
        except HttpError as e:
            logger.error(f"YouTube API error getting trending videos: {e}")
            return []
