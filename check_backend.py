"""
Quick Backend Health Check Script
Run this to verify your backend is working properly
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def check_backend():
    print("🔍 Checking Backend Health...\n")
    print("=" * 70)
    
    # 1. Check root endpoint
    print("\n1️⃣ Testing Root Endpoint (GET /)")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ Response: {json.dumps(response.json(), indent=6)}")
        else:
            print(f"   ❌ Failed: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # 2. Check health endpoint
    print("\n2️⃣ Testing Health Endpoint (GET /health)")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            print(f"   ✅ Response: {json.dumps(response.json(), indent=6)}")
        else:
            print(f"   ❌ Failed: {response.text}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # 3. Check API endpoint
    print("\n3️⃣ Testing API Endpoint (GET /api/v1/home/courses)")
    try:
        response = requests.get(f"{BASE_URL}/api/v1/home/courses")
        print(f"   Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"   ✅ Found {len(data.get('courses', []))} courses")
        else:
            print(f"   ⚠️ Status: {response.status_code}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 70)
    print("\n✅ Backend Check Complete!")
    print("\n💡 If all tests passed, your backend is working correctly!")
    print("   You can now connect your frontend to http://localhost:8000")

if __name__ == "__main__":
    check_backend()
