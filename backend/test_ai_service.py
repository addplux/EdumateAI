#!/usr/bin/env python3
"""
Test script for AI service directly
"""
import asyncio
import sys
import os

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.ai_service import ai_service

async def test_ai_service():
    """Test AI service directly"""
    print("🧪 Testing AI Service Directly...")
    print("=" * 50)
    
    # Test 1: Check if AI service is configured
    print("\n1️⃣ Checking AI Service Configuration...")
    if ai_service.client:
        print("✅ OpenAI client is configured")
    else:
        print("⚠️ OpenAI client is not configured (using placeholder key)")
    
    # Test 2: Test tutor response
    print("\n2️⃣ Testing Tutor Response...")
    try:
        response = await ai_service.generate_tutor_response(
            user_message="What is Python?",
            subject="programming",
            difficulty_level="beginner"
        )
        print(f"✅ Tutor Response Generated")
        print(f"   Response: {response.get('response', 'No response')}")
        print(f"   Model: {response.get('model_used', 'Unknown')}")
    except Exception as e:
        print(f"❌ Tutor Response failed: {e}")
    
    # Test 3: Test quiz generation
    print("\n3️⃣ Testing Quiz Generation...")
    try:
        questions = await ai_service.generate_quiz_questions(
            topic="Python basics",
            difficulty="beginner",
            num_questions=2
        )
        print(f"✅ Quiz Questions Generated: {len(questions)}")
        for i, q in enumerate(questions[:2]):
            print(f"   Q{i+1}: {q.get('question', 'No question')}")
    except Exception as e:
        print(f"❌ Quiz Generation failed: {e}")
    
    # Test 4: Test content generation
    print("\n4️⃣ Testing Content Generation...")
    try:
        content = await ai_service.generate_lesson_content(
            topic="Python variables",
            difficulty="beginner",
            content_type="lesson"
        )
        print(f"✅ Content Generated: {len(content.get('content', ''))} characters")
        print(f"   Preview: {content.get('content', '')[:100]}...")
    except Exception as e:
        print(f"❌ Content Generation failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 AI Service Testing Complete!")

if __name__ == "__main__":
    asyncio.run(test_ai_service())
