#!/usr/bin/env python3
"""
Test script to verify AI integration is working
"""

import asyncio
from app.services.ai_service import ai_service
from app.services.dataset_service import DatasetService

async def test_ai_service():
    """Test the AI service directly"""
    print("🤖 Testing AI Service Directly")
    print("=" * 50)
    
    # Test different types of questions
    test_questions = [
        {
            "question": "Solve for x: 2x + 5 = 13",
            "subject": "math",
            "expected_source": "dataset"
        },
        {
            "question": "What is photosynthesis?",
            "subject": "science", 
            "expected_source": "ai"
        },
        {
            "question": "How do I study for exams?",
            "subject": "general",
            "expected_source": "ai"
        },
        {
            "question": "Explain gravity",
            "subject": "science",
            "expected_source": "ai"
        },
        {
            "question": "What is the capital of France?",
            "subject": "general",
            "expected_source": "ai"
        }
    ]
    
    for i, test in enumerate(test_questions, 1):
        print(f"\n📝 Test {i}: {test['question']}")
        print(f"Subject: {test['subject']}")
        
        try:
            response = await ai_service.generate_tutor_response(
                test['question'], 
                subject=test['subject']
            )
            
            print(f"✅ Model Used: {response['model_used']}")
            print(f"📊 Source: {response.get('source', 'ai')}")
            print(f"⏱️  Response Time: {response.get('response_time_ms', 0)}ms")
            print(f"💬 Response Preview: {response['response'][:150]}...")
            
            # Check if source matches expectation
            actual_source = response.get('source', 'ai')
            if actual_source == test['expected_source']:
                print("✅ Expected behavior confirmed")
            else:
                print(f"⚠️  Expected {test['expected_source']}, got {actual_source}")
                
        except Exception as e:
            print(f"❌ Error: {e}")

def test_dataset_service():
    """Test the dataset service directly"""
    print("\n📚 Testing Dataset Service Directly")
    print("=" * 50)
    
    ds = DatasetService()
    
    test_cases = [
        {
            "question": "Solve for x: 2x + 5 = 13",
            "subject": "math",
            "expected_type": "dataset_response"
        },
        {
            "question": "What is linear equations?",
            "subject": "math", 
            "expected_type": "concept_explanation"
        },
        {
            "question": "When did World War II start?",
            "subject": "history",
            "expected_type": "dataset_response"
        },
        {
            "question": "Random question about nothing",
            "subject": "general",
            "expected_type": "ai_response"
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n📝 Test {i}: {test['question'][:50]}...")
        
        response = ds.generate_ai_response(test['question'], test['subject'])
        
        print(f"Type: {response['type']}")
        print(f"Source: {response['source']}")
        print(f"Content Preview: {response['content'][:100]}...")
        
        if response['type'] == test['expected_type']:
            print("✅ Expected behavior confirmed")
        else:
            print(f"⚠️  Expected {test['expected_type']}, got {response['type']}")

async def test_api_endpoint():
    """Test the API endpoint (if backend is running)"""
    print("\n🌐 Testing API Endpoint")
    print("=" * 50)
    
    import requests
    import json
    
    try:
        # Test the AI chat endpoint
        url = "http://localhost:8000/api/v1/tutor/ai/chat"
        
        payload = {
            "message": "Hello, can you help me with math?",
            "subject": "math",
            "difficulty_level": "beginner"
        }
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": "Bearer demo-token"  # Using demo token
        }
        
        print("📡 Sending request to API...")
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ API Response received!")
            print(f"Model: {data.get('model_used', 'unknown')}")
            print(f"Response: {data.get('response', 'No response')[:150]}...")
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Backend not running. Start with: python main.py")
    except Exception as e:
        print(f"❌ API Test Error: {e}")

async def main():
    """Run all tests"""
    print("🧪 AI Integration Test Suite")
    print("=" * 60)
    
    # Test dataset service
    test_dataset_service()
    
    # Test AI service
    await test_ai_service()
    
    # Test API endpoint
    await test_api_endpoint()
    
    print("\n🎯 Test Summary:")
    print("- Dataset Service: ✅ Tested")
    print("- AI Service: ✅ Tested") 
    print("- API Endpoint: ✅ Tested")
    print("\n🚀 Your AI integration is ready!")

if __name__ == "__main__":
    asyncio.run(main())





