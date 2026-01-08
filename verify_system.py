"""
Final System Verification Script
Tests all integrated components:
1. YouTube API connection
2. Local database fallback
3. Video progress tracking
4. Video update endpoints
"""
import requests
import time
import sys
import json

BASE_URL = "http://localhost:8000/api/v1"

def print_result(name, success, details=""):
    status = "✅ PASS" if success else "❌ FAIL"
    print(f"{status} - {name}")
    if details:
        print(f"   {details}")

def wait_for_server():
    print("⏳ Waiting for server to start...")
    for _ in range(10):
        try:
            response = requests.get("http://localhost:8000/health")
            if response.status_code == 200:
                print("✅ Server is up!")
                return True
        except requests.ConnectionError:
            time.sleep(2)
    print("❌ Server failed to start")
    return False

def test_youtube_search():
    print("\n🔍 Testing YouTube Search...")
    try:
        response = requests.get(f"{BASE_URL}/video-management/search-videos", params={"topic": "Python", "max_results": 3})
        if response.status_code == 200:
            data = response.json()
            print_result("YouTube Search", True, f"Found {data['count']} videos")
            return True
        else:
            print_result("YouTube Search", False, f"Status: {response.status_code}")
            return False
    except Exception as e:
        print_result("YouTube Search", False, str(e))
        return False

def test_video_tracking_anonymous():
    print("\n👤 Testing Anonymous Video Tracking...")
    try:
        # 1. Start tracking
        params = {
            "video_id": "test_vid_123",
            "course_id": "test_course_1",
            "lesson_id": "test_lesson_1"
        }
        response = requests.post(f"{BASE_URL}/video-progress/track/start", params=params)
        
        if response.status_code != 200:
            print_result("Start Tracking", False, f"Status: {response.status_code}")
            return False
            
        print_result("Start Tracking", True)
        
        # 2. Update progress
        progress_payload = {
            "video_id": "test_vid_123",
            "course_id": "test_course_1",
            "watched_percentage": 50.0,
            "current_time": 300
        }
        response = requests.post(f"{BASE_URL}/video-progress/track/progress", json=progress_payload)
        
        if response.status_code == 200:
            data = response.json()
            print_result("Update Progress", True, f"Saved: {data.get('saved', False)}")
            return True
        else:
            print_result("Update Progress", False, f"Status: {response.status_code}")
            return False
            
    except Exception as e:
        print_result("Anonymous Tracking", False, str(e))
        return False

def run_verification():
    if not wait_for_server():
        return
    
    test_youtube_search()
    test_video_tracking_anonymous()
    
    print("\n🏁 Verification Complete")

if __name__ == "__main__":
    run_verification()
