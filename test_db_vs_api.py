"""
Test if video progress data exists in database but isn't being retrieved
"""

import requests
import json

BASE_URL = "http://localhost:8000"

def test_database_vs_api():
    print("🔍 Testing Database vs API Retrieval\n")
    print("=" * 70)
    
    # First, let's check what the API returns
    print("\n1️⃣ Testing API endpoint: GET /api/v1/video-progress/user/progress")
    print("   (This is what the Progress tab calls)")
    
    try:
        # Try without auth first
        response = requests.get(f"{BASE_URL}/api/v1/video-progress/user/progress")
        print(f"\n   Status Code: {response.status_code}")
        
        if response.status_code == 401:
            print("   ⚠️  401 Unauthorized - Need to be logged in")
            print("\n   💡 This means:")
            print("      - The endpoint exists ✅")
            print("      - But requires authentication 🔐")
            print("      - You need to log in to the app first")
            
        elif response.status_code == 200:
            data = response.json()
            print(f"   ✅ Success! Response:")
            print(f"   {json.dumps(data, indent=6)}")
            
            # Check if data is empty
            if not data or (isinstance(data, dict) and not data.get('progress')):
                print("\n   ⚠️  API returned empty data!")
                print("   This could mean:")
                print("      1. No videos have been watched yet")
                print("      2. Data exists in DB but query is wrong")
                
        elif response.status_code == 404:
            print("   ❌ 404 Not Found - Endpoint doesn't exist!")
            print("   The route might not be registered correctly")
            
        else:
            print(f"   ❌ Unexpected status: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("   ❌ Cannot connect to backend!")
        print("   Make sure the backend is running on http://localhost:8000")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n" + "=" * 70)
    print("\n📋 NEXT STEPS:")
    print("\n   Option 1: Check if you're logged in")
    print("   -----------------------------------------")
    print("   1. Open your app")
    print("   2. Go to Profile tab")
    print("   3. Make sure you see your username/email")
    print("   4. If not logged in, click 'Login'")
    
    print("\n   Option 2: Check database directly")
    print("   -----------------------------------------")
    print("   1. Open Supabase dashboard")
    print("   2. Go to Table Editor")
    print("   3. Open 'video_progress' table")
    print("   4. Check if there are any rows")
    print("   5. Note the 'user_id' values")
    
    print("\n   Option 3: Test with authentication")
    print("   -----------------------------------------")
    print("   1. Login to the app")
    print("   2. Open browser DevTools (F12)")
    print("   3. Go to Console tab")
    print("   4. Run this:")
    print("""
   fetch('http://localhost:8000/api/v1/video-progress/user/progress', {
       headers: {
           'Authorization': 'Bearer ' + localStorage.getItem('auth_token')
       }
   })
   .then(r => r.json())
   .then(data => console.log('Progress Data:', data))
   .catch(err => console.error('Error:', err));
   """)
    
    print("\n" + "=" * 70)

if __name__ == "__main__":
    test_database_vs_api()
