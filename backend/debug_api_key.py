#!/usr/bin/env python3
"""
Debug script to check API key loading
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("🔍 Debugging API Key Loading...")
print("=" * 50)

# Check if .env file exists
if os.path.exists('.env'):
    print("✅ .env file exists")
else:
    print("❌ .env file not found")

# Check environment variable
api_key = os.getenv('OPENAI_API_KEY')
print(f"\n🔑 OPENAI_API_KEY from environment:")
if api_key:
    print(f"   Length: {len(api_key)} characters")
    print(f"   Starts with: {api_key[:10]}...")
    print(f"   Ends with: ...{api_key[-10:]}")
    
    if api_key.startswith("sk-placeholder"):
        print("⚠️  Still using placeholder key!")
    elif api_key.startswith("sk-proj-"):
        print("✅ Using your new API key!")
    else:
        print("❓ Unknown key format")
else:
    print("❌ No API key found in environment")

# Check if the key is being loaded by the config
try:
    from app.core.config import settings
    print(f"\n⚙️  Settings.OPENAI_API_KEY:")
    if settings.OPENAI_API_KEY:
        print(f"   Length: {len(settings.OPENAI_API_KEY)} characters")
        print(f"   Starts with: {settings.OPENAI_API_KEY[:10]}...")
        print(f"   Ends with: ...{settings.OPENAI_API_KEY[-10:]}")
    else:
        print("❌ No API key in settings")
except Exception as e:
    print(f"❌ Error loading settings: {e}")

print("\n" + "=" * 50)














