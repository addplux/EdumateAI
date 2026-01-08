"""
Test script to verify the Programming Q&A API endpoints are working.
"""

import requests
import json

# Base URL for the API
BASE_URL = "http://localhost:8000"

def test_api_endpoints():
    """Test the Programming Q&A API endpoints."""
    print("🧪 Testing Programming Q&A API Endpoints")
    print("=" * 50)
    
    # Test 1: Health check
    print("\n1. Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"Response: {response.json()}")
        else:
            print(f"❌ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Health check error: {e}")
    
    # Test 2: Programming Q&A health
    print("\n2. Testing Programming Q&A health...")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/programming-qa/health")
        if response.status_code == 200:
            print("✅ Programming Q&A health check passed")
            print(f"Response: {response.json()}")
        else:
            print(f"❌ Programming Q&A health check failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Programming Q&A health check error: {e}")
    
    # Test 3: Ask programming question
    print("\n3. Testing ask programming question...")
    try:
        data = {
            "question": "What is the difference between let and const in JavaScript?",
            "context": "I'm learning JavaScript basics"
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/programming-qa/ask",
            json=data,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 200:
            print("✅ Ask programming question passed")
            result = response.json()
            print(f"Response: {result['response'][:200]}...")
        else:
            print(f"❌ Ask programming question failed: {response.status_code}")
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"❌ Ask programming question error: {e}")
    
    # Test 4: Code review
    print("\n4. Testing code review...")
    try:
        data = {
            "code_snippet": "function add(a, b) { return a + b; }",
            "language": "javascript"
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/programming-qa/review-code",
            json=data,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 200:
            print("✅ Code review passed")
            result = response.json()
            print(f"Response: {result['response'][:200]}...")
        else:
            print(f"❌ Code review failed: {response.status_code}")
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"❌ Code review error: {e}")
    
    # Test 5: Explain concept
    print("\n5. Testing explain concept...")
    try:
        data = {
            "concept": "recursion",
            "language": "javascript"
        }
        response = requests.post(
            f"{BASE_URL}/api/v1/programming-qa/explain-concept",
            json=data,
            headers={"Content-Type": "application/json"}
        )
        if response.status_code == 200:
            print("✅ Explain concept passed")
            result = response.json()
            print(f"Response: {result['response'][:200]}...")
        else:
            print(f"❌ Explain concept failed: {response.status_code}")
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"❌ Explain concept error: {e}")
    
    print("\n" + "=" * 50)
    print("🎉 API endpoint testing completed!")

if __name__ == "__main__":
    test_api_endpoints()
