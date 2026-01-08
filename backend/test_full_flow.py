#!/usr/bin/env python3
"""
Test the complete user registration → JWT token → AI chat flow
"""
import asyncio
import httpx
import json

async def test_complete_flow():
    """Test complete user flow"""
    base_url = "http://localhost:8000"
    
    print("🧪 Testing Complete User Flow...")
    print("=" * 50)
    
    # Step 1: Register a user
    print("\n1️⃣ Testing User Registration...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/api/v1/auth/register",
                json={
                    "email": "test@example.com",
                    "password": "password123",
                    "username": "testuser"
                }
            )
            print(f"✅ Registration: {response.status_code}")
            if response.status_code == 200:
                user_data = response.json()
                print(f"   User ID: {user_data.get('id', 'Unknown')}")
                print(f"   Email: {user_data.get('email', 'Unknown')}")
                print(f"   Username: {user_data.get('username', 'Unknown')}")
            else:
                print(f"   Error: {response.text}")
                return
    except Exception as e:
        print(f"❌ Registration failed: {e}")
        return
    
    # Step 2: Login to get JWT token
    print("\n2️⃣ Testing User Login...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/api/v1/auth/login",
                json={
                    "email": "test@example.com",
                    "password": "password123"
                }
            )
            print(f"✅ Login: {response.status_code}")
            if response.status_code == 200:
                login_data = response.json()
                token = login_data.get('access_token')
                print(f"   Token: {token[:20]}..." if token else "No token")
            else:
                print(f"   Error: {response.text}")
                return
    except Exception as e:
        print(f"❌ Login failed: {e}")
        return
    
    # Step 3: Test AI Chat with JWT token
    print("\n3️⃣ Testing AI Chat with Authentication...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/api/v1/tutor/ai/chat",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                },
                json={
                    "message": "What is machine learning?",
                    "subject": "computer science",
                    "difficulty_level": "beginner"
                }
            )
            print(f"✅ AI Chat: {response.status_code}")
            if response.status_code == 200:
                ai_data = response.json()
                print(f"   AI Response: {ai_data.get('response', 'No response')[:100]}...")
                print(f"   Model Used: {ai_data.get('model_used', 'Unknown')}")
            else:
                print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ AI Chat failed: {e}")
    
    # Step 4: Test Quiz Generation with JWT token
    print("\n4️⃣ Testing Quiz Generation with Authentication...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/api/v1/learn/courses/generate-quiz",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                },
                json={
                    "topic": "Python basics",
                    "difficulty": "beginner",
                    "num_questions": 2
                }
            )
            print(f"✅ Quiz Generation: {response.status_code}")
            if response.status_code == 200:
                quiz_data = response.json()
                print(f"   Questions Generated: {len(quiz_data.get('questions', []))}")
                for i, q in enumerate(quiz_data.get('questions', [])[:2]):
                    print(f"   Q{i+1}: {q.get('question', 'No question')}")
            else:
                print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Quiz Generation failed: {e}")
    
    # Step 5: Test Content Generation with JWT token
    print("\n5️⃣ Testing Content Generation with Authentication...")
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{base_url}/api/v1/learn/courses/generate-content",
                headers={
                    "Authorization": f"Bearer {token}",
                    "Content-Type": "application/json"
                },
                json={
                    "topic": "Python variables",
                    "difficulty": "beginner",
                    "content_type": "lesson"
                }
            )
            print(f"✅ Content Generation: {response.status_code}")
            if response.status_code == 200:
                content_data = response.json()
                print(f"   Content Generated: {len(content_data.get('content', ''))} characters")
                print(f"   Preview: {content_data.get('content', '')[:100]}...")
            else:
                print(f"   Error: {response.text}")
    except Exception as e:
        print(f"❌ Content Generation failed: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 Complete Flow Testing Complete!")

if __name__ == "__main__":
    asyncio.run(test_complete_flow())
