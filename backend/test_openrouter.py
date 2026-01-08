#!/usr/bin/env python3
"""
Test script for OpenRouter API
"""
import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_openrouter_connection():
    """Test OpenRouter API connection directly"""
    print("🧪 Testing OpenRouter API Connection...")
    print("=" * 50)
    
    # Get API key from environment
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ OPENAI_API_KEY not found in environment")
        return
    
    print(f"🔑 API Key found: {api_key[:10]}...")
    
    if api_key.startswith("sk-placeholder"):
        print("⚠️ Using placeholder API key - OpenRouter calls will fail")
        return
    
    try:
        # Test OpenRouter API
        print("\n1️⃣ Testing OpenRouter API...")
        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "http://localhost:8000",
                "X-Title": "Learning App Backend"
            },
            data=json.dumps({
                "model": "openai/gpt-3.5-turbo",
                "messages": [
                    {"role": "user", "content": "Say 'Hello, OpenRouter is working!'"}
                ],
                "max_tokens": 50
            })
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ OpenRouter API is working!")
            print(f"   Response: {data['choices'][0]['message']['content']}")
            print(f"   Model: {data['model']}")
            if 'usage' in data:
                print(f"   Tokens used: {data['usage'].get('total_tokens', 'Unknown')}")
        else:
            print(f"❌ OpenRouter API test failed: {response.status_code}")
            print(f"   Error: {response.text}")
        
    except Exception as e:
        print(f"❌ OpenRouter API test failed: {e}")
        print("💡 Check your API key and internet connection")

if __name__ == "__main__":
    test_openrouter_connection()














