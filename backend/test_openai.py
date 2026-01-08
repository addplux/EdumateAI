#!/usr/bin/env python3
"""
Test script for OpenAI API functionality
"""
import asyncio
import httpx
import json

async def test_openai_endpoints():
    """Test OpenAI API endpoints"""
    base_url = "http://localhost:8000"
    
    print("🧪 Testing OpenAI API Endpoints...")
    print("=" * 50)
    
    # Test 1: Health Check
    print("\n1️⃣ Testing Health Check...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{base_url}/health")
            print(f"✅ Health Check: {response.status_code}")
            print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"❌ Health Check failed: {e}")
    
    # Test 2: AI Chat
    print("\n2️⃣ Testing AI Chat...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/api/v1/tutor/ai/chat",
                json={
                    "message": "Explain machine learning in simple terms",
                    "subject": "computer science",
                    "difficulty_level": "beginner"
                }
            )
            print(f"✅ AI Chat: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   AI Response: {data.get('response', 'No response')}")
                print(f"   Model Used: {data.get('model_used', 'Unknown')}")
            else:
                print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ AI Chat failed: {e}")
    
    # Test 3: Quiz Generation
    print("\n3️⃣ Testing Quiz Generation...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/api/v1/learn/generate-quiz",
                json={
                    "topic": "Python basics",
                    "difficulty": "beginner",
                    "num_questions": 2
                }
            )
            print(f"✅ Quiz Generation: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   Questions Generated: {len(data.get('questions', []))}")
                for i, q in enumerate(data.get('questions', [])[:2]):
                    print(f"   Q{i+1}: {q.get('question', 'No question')}")
            else:
                print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Quiz Generation failed: {e}")
    
    # Test 4: Content Generation
    print("\n4️⃣ Testing Content Generation...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/api/v1/learn/generate-content",
                json={
                    "topic": "Python programming",
                    "difficulty": "beginner",
                    "content_type": "lesson"
                }
            )
            print(f"✅ Content Generation: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                print(f"   Content Generated: {len(data.get('content', ''))} characters")
                print(f"   Preview: {data.get('content', '')[:100]}...")
            else:
                print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Content Generation failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 OpenAI API Testing Complete!")

if __name__ == "__main__":
    asyncio.run(test_openai_endpoints())
