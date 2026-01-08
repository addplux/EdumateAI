#!/usr/bin/env python3
"""
Simple test for OpenAI API connection
"""
import os
import sys
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def test_openai_connection():
    """Test OpenAI API connection directly"""
    print("🧪 Testing OpenAI API Connection...")
    print("=" * 50)
    
    # Get API key from environment
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("❌ OPENAI_API_KEY not found in environment")
        return
    
    print(f"🔑 API Key found: {api_key[:10]}...")
    
    if api_key.startswith("sk-placeholder"):
        print("⚠️ Using placeholder API key - OpenAI calls will fail")
        print("📝 Please set your real OpenAI API key in the .env file")
        return
    
    try:
        # Initialize OpenAI client
        client = OpenAI(api_key=api_key)
        
        # Test simple completion
        print("\n1️⃣ Testing Simple Completion...")
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": "Say 'Hello, OpenAI is working!'"}
            ],
            max_tokens=50
        )
        
        print("✅ OpenAI API is working!")
        print(f"   Response: {response.choices[0].message.content}")
        print(f"   Model: {response.model}")
        print(f"   Tokens used: {response.usage.total_tokens}")
        
    except Exception as e:
        print(f"❌ OpenAI API test failed: {e}")
        print("💡 Check your API key and internet connection")

if __name__ == "__main__":
    test_openai_connection()
