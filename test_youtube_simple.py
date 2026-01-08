"""
Simple YouTube API test
"""
from googleapiclient.discovery import build

API_KEY = "AIzaSyCYWhDVqMBXA_AiUYyIrvl6ex6DiftK-wo"

print("🔍 Testing YouTube API Connection...\n")

try:
    # Build YouTube client
    youtube = build('youtube', 'v3', developerKey=API_KEY)
    
    # Search for Python videos
    print("Searching for Python programming videos...")
    search_response = youtube.search().list(
        q="Python programming tutorial",
        part='id,snippet',
        type='video',
        maxResults=5,
        order='relevance'
    ).execute()
    
    videos = search_response.get('items', [])
    
    if videos:
        print(f"\n✅ Found {len(videos)} videos!\n")
        for i, item in enumerate(videos, 1):
            snippet = item['snippet']
            video_id = item['id']['videoId']
            print(f"{i}. {snippet['title']}")
            print(f"   Channel: {snippet['channelTitle']}")
            print(f"   URL: https://www.youtube.com/watch?v={video_id}\n")
        
        print("✅ YouTube API is working correctly!")
    else:
        print("❌ No videos found")
        
except Exception as e:
    print(f"❌ Error: {e}")
