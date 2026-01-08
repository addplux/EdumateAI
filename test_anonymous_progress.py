"""
Test video progress with optional authentication (anonymous users)
"""

import requests
import json

BASE_URL = "http://localhost:8000"

print("🧪 Testing Video Progress with Anonymous Users\n")
print("=" * 70)

# Test 1: Start tracking without authentication
print("\n1️⃣ Testing: Start video tracking (anonymous)")
try:
    response = requests.post(
        f"{BASE_URL}/api/v1/video-progress/track/start",
        params={
            "video_id": "test-video-123",
            "course_id": "test-course",
            "lesson_id": "test-lesson"
        }
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✅ Success! Anonymous tracking works!")
        print(f"   Response: {json.dumps(response.json(), indent=6)}")
    else:
        print(f"   ❌ Error: {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 2: Update progress without authentication
print("\n2️⃣ Testing: Update video progress (anonymous)")
try:
    response = requests.post(
        f"{BASE_URL}/api/v1/video-progress/track/progress",
        json={
            "video_id": "test-video-123",
            "course_id": "test-course",
            "current_time": 45.5,
            "duration": 300.0,
            "watched_percentage": 15.2
        }
    )
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✅ Success! Progress update works!")
        data = response.json()
        print(f"   Watched: {data.get('watched_percentage')}%")
    else:
        print(f"   ❌ Error: {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test 3: Get user progress without authentication
print("\n3️⃣ Testing: Get user progress (anonymous)")
try:
    response = requests.get(f"{BASE_URL}/api/v1/video-progress/user/progress")
    print(f"   Status: {response.status_code}")
    if response.status_code == 200:
        print(f"   ✅ Success! Can retrieve progress!")
        data = response.json()
        print(f"   User ID: {data.get('user_id')}")
        print(f"   Progress data: {json.dumps(data.get('progress', {}), indent=6)}")
    else:
        print(f"   ❌ Error: {response.text}")
except Exception as e:
    print(f"   ❌ Error: {e}")

print("\n" + "=" * 70)
print("\n✅ SUMMARY:")
print("\n   If all tests show 200 status:")
print("   - Anonymous users can now track video progress ✅")
print("   - Progress tab will work without login ✅")
print("   - 403 Forbidden errors are fixed ✅")
print("\n   If you see errors:")
print("   - Backend might need restart")
print("   - Check terminal logs for details")

print("\n" + "=" * 70)
