#!/usr/bin/env python3
"""
Test the API endpoint directly
"""

import requests
import json
import time

def test_api_endpoint():
    """Test the AI chat API endpoint"""
    print("🌐 Testing API Endpoint")
    print("=" * 50)
    
    # Wait a moment for server to start
    print("⏳ Waiting for server to start...")
    time.sleep(3)
    
    url = "http://localhost:8000/api/v1/tutor/ai/chat"
    
    test_cases = [
        {
            "message": "Solve for x: 2x + 5 = 13",
            "subject": "math",
            "difficulty_level": "beginner"
        },
        {
            "message": "What is photosynthesis?",
            "subject": "science", 
            "difficulty_level": "beginner"
        },
        {
            "message": "How do I study for exams?",
            "subject": "general",
            "difficulty_level": "beginner"
        }
    ]
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": "Bearer demo-token"
    }
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📝 Test {i}: {test_case['message']}")
        print(f"Subject: {test_case['subject']}")
        
        try:
            response = requests.post(url, json=test_case, headers=headers, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                print("✅ API Response received!")
                print(f"Model: {data.get('model_used', 'unknown')}")
                print(f"Response: {data.get('response', 'No response')[:200]}...")
            else:
                print(f"❌ API Error: {response.status_code}")
                print(f"Response: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Backend not running. Make sure to start with: python main.py")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_api_endpoint()





