"""
Test Video Progress Tracking System
"""

import asyncio
import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.video_progress_service import video_progress_service

async def test_video_progress():
    """Test the video progress tracking functionality"""
    print("🧪 Testing Video Progress Tracking System")
    print("=" * 50)

    # Test 1: Track video start
    print("\n1. Testing video start tracking...")
    result = await video_progress_service.track_video_start(
        user_id="test_user_123",
        video_id="EerdGm-ehJQ",
        course_id="1",
        course_title="JavaScript Fundamentals",
        video_title="JavaScript Programming - Full Course"
    )
    print(f"✅ Video start tracked: {result}")

    # Test 2: Track video progress
    print("\n2. Testing video progress tracking...")
    result = await video_progress_service.track_video_progress(
        user_id="test_user_123",
        video_id="EerdGm-ehJQ",
        course_id="1",
        current_time=120,  # 2 minutes
        duration=600,      # 10 minutes total
        is_paused=False
    )
    print(f"✅ Progress tracked: {result}")

    # Test 3: Track more progress (near completion)
    print("\n3. Testing near-completion progress...")
    result = await video_progress_service.track_video_progress(
        user_id="test_user_123",
        video_id="EerdGm-ehJQ",
        course_id="1",
        current_time=540,   # 9 minutes (90%)
        duration=600,      # 10 minutes total
        is_paused=False
    )
    print(f"✅ Near-completion tracked: {result}")

    # Test 4: Track video pause
    print("\n4. Testing video pause tracking...")
    result = await video_progress_service.track_video_pause(
        user_id="test_user_123",
        video_id="EerdGm-ehJQ",
        course_id="1",
        paused_at=300  # 5 minutes
    )
    print(f"✅ Video pause tracked: {result}")

    # Test 5: Get video progress
    print("\n5. Testing get video progress...")
    result = await video_progress_service.get_video_progress(
        user_id="test_user_123",
        video_id="EerdGm-ehJQ",
        course_id="1"
    )
    print(f"✅ Video progress retrieved: {result}")

    # Test 6: Track another video
    print("\n6. Testing another video...")
    result = await video_progress_service.track_video_start(
        user_id="test_user_123",
        video_id="CBYHwZcbD-s",
        course_id="4",
        course_title="Data Structures",
        video_title="Introduction to Data Structures in Python"
    )
    print(f"✅ Second video start tracked: {result}")

    # Test 7: Get course analytics
    print("\n7. Testing course video analytics...")
    result = await video_progress_service.get_course_video_analytics(
        user_id="test_user_123",
        course_id="1"
    )
    print(f"✅ Course analytics: {result}")

    # Test 8: Get student insights
    print("\n8. Testing student video insights...")
    result = await video_progress_service.get_student_video_insights(
        user_id="test_user_123"
    )
    print(f"✅ Student insights: {result}")

    print("\n" + "=" * 50)
    print("🎉 Video progress tracking tests completed!")

if __name__ == "__main__":
    asyncio.run(test_video_progress())













