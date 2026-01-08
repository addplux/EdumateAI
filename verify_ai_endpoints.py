import requests
import json
import sys

BASE_URL = "http://localhost:8000"

def test_endpoint(name, url, payload):
    print(f"\nTesting {name}...")
    print(f"URL: {url}")
    try:
        response = requests.post(url, json=payload, timeout=10)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            # Truncate long responses for display
            resp_text = data.get('response', str(data))
            if len(resp_text) > 100:
                resp_text = resp_text[:100] + "..."
            print(f"✅ Success! Response: {resp_text}")
            return True
        else:
            print(f"❌ Failed. Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("🚀 Starting AI Endpoints Verification")
    print("-" * 40)
    
    # Test 1: AI Tutor
    tutor_payload = {
        "message": "Hello, I want to learn Python",
        "subject": "python",
        "difficulty_level": "beginner"
    }
    tutor_ok = test_endpoint(
        "AI Tutor", 
        f"{BASE_URL}/api/v1/tutor/ai/chat", 
        tutor_payload
    )
    
    # Test 2: Programming Q&A (Ask)
    qa_payload = {
        "question": "What is a variable?",
        "context": "learning programming"
    }
    qa_ok = test_endpoint(
        "Programming Q&A", 
        f"{BASE_URL}/api/v1/programming-qa/ask", 
        qa_payload
    )
    
    print("\n" + "-" * 40)
    if tutor_ok and qa_ok:
        print("✅ ALL SYSTEMS GO: Both endpoints are working correctly!")
    else:
        print("⚠️ ISSUES FOUND: Some endpoints failed.")

if __name__ == "__main__":
    main()
