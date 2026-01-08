import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

def debug_tracking():
    print("Trying anonymous tracking...")
    params = {
        "video_id": "test_vid_123",
        "course_id": "test_course_1",
        "lesson_id": "test_lesson_1"
    }
    try:
        response = requests.post(f"{BASE_URL}/video-progress/track/start", params=params)
        print(f"Status Code: {response.status_code}")
        print("Response Body:")
        try:
            print(json.dumps(response.json(), indent=2))
        except:
            print(response.text)
    except Exception as e:
        print(f"Request failed: {e}")

if __name__ == "__main__":
    debug_tracking()
