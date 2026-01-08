"""
Test video progress tracking to debug why Progress tab shows no data
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_video_progress():
    print("🔍 Testing Video Progress Tracking\n")
    print("=" * 60)
    
    # Test 1: Check if video progress endpoint exists
    print("\n1️⃣ Testing video progress endpoint...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/video-progress/user/progress")
        print(f"   Status: {response.status_code}")
        if response.status_code == 401:
            print("   ⚠️  Authentication required!")
            print("   You need to be logged in to see video progress")
        elif response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success! Data: {json.dumps(data, indent=2)}")
        else:
            print(f"   ❌ Error: {response.text}")
    except Exception as e:
        print(f"   ❌ Connection error: {e}")
    
    # Test 2: Try to track a test video (without auth)
    print("\n2️⃣ Testing video tracking (track/start)...")
    try:
        test_data = {
            "video_id": "test-video-123",
            "course_id": "test-course",
            "course_title": "Test Course",
            "video_title": "Test Video"
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/video-progress/track/start",
            params=test_data
        )
        print(f"   Status: {response.status_code}")
        if response.status_code == 401:
            print("   ⚠️  Authentication required!")
        elif response.status_code == 200:
            print(f"   ✅ Video tracking started!")
        else:
            print(f"   Response: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Check database directly
    print("\n3️⃣ Checking database for video_progress table...")
    print("   Run this SQL query in your Supabase dashboard:")
    print("   SELECT * FROM video_progress LIMIT 10;")
    
    print("\n" + "=" * 60)
    print("\n📋 DIAGNOSIS:")
    print("   1. If you see '401 Authentication required' - You need to log in first")
    print("   2. If you see '200 Success' but empty data - No videos have been tracked yet")
    print("   3. Watch a video for at least 5 seconds to create tracking data")
    print("\n💡 TO FIX:")
    print("   1. Make sure you're logged in to the app")
    print("   2. Play any video from the Learn tab")
    print("   3. Wait at least 5 seconds")
    print("   4. Go to Progress tab - you should see the video!")

if __name__ == "__main__":
    test_video_progress()
