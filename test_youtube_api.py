"""
Test YouTube API connection and video search
"""
import sys
sys.path.insert(0, 'backend')

from app.services.youtube_service import YouTubeService
from app.core.config import settings

print("🔍 Testing YouTube API Connection...\n")

# Initialize YouTube service
youtube = YouTubeService(settings.YOUTUBE_API_KEY)

# Search for Python videos
print("Searching for Python programming videos...")
videos = youtube.search_programming_videos("Python", max_results=5)

if videos:
    print(f"\n✅ Found {len(videos)} videos!\n")
    for i, video in enumerate(videos, 1):
        print(f"{i}. {video['title']}")
        print(f"   Channel: {video['channel']}")
        print(f"   Views: {video['view_count']:,} | Likes: {video['like_count']:,}")
        print(f"   Duration: {video['duration']} seconds")
        print(f"   URL: {video['embed_url']}\n")
else:
    print("❌ No videos found")
