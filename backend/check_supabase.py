"""
Quick script to check Supabase connection and credentials
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def check_supabase_config():
    """Check if Supabase is properly configured"""
    print("🔍 Checking Supabase Configuration...")
    print("=" * 60)
    
    # Check SUPABASE_URL
    url = os.getenv("SUPABASE_URL", "")
    if url and url != "https://jkkmperbdkpaqecdtgrk.supabase.co":
        print(f"✅ SUPABASE_URL is set")
        print(f"   URL: {url[:30]}...")
    else:
        print("❌ SUPABASE_URL is not properly set")
        print("   Please update .env with your actual Supabase URL")
        print("   Example: SUPABASE_URL=https://yourproject.supabase.co")
    
    print()
    
    # Check SUPABASE_ANON_KEY
    anon_key = os.getenv("SUPABASE_ANON_KEY", "")
    if anon_key and len(anon_key) > 100 and not anon_key.endswith("placeholder"):
        print(f"✅ SUPABASE_ANON_KEY is set")
        print(f"   Key: {anon_key[:20]}...{anon_key[-20:]}")
    else:
        print("❌ SUPABASE_ANON_KEY is not properly set")
        print("   Please update .env with your actual Anon key")
        print("   Get it from: Supabase Dashboard → Settings → API")
    
    print()
    
    # Check SUPABASE_SERVICE_ROLE_KEY
    service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    if service_key and len(service_key) > 100 and service_key != "your_supabase_service_role_key_here":
        print(f"✅ SUPABASE_SERVICE_ROLE_KEY is set")
        print(f"   Key: {service_key[:20]}...{service_key[-20:]}")
    else:
        print("❌ SUPABASE_SERVICE_ROLE_KEY is not properly set")
        print("   Please update .env with your actual Service Role key")
        print("   Get it from: Supabase Dashboard → Settings → API")
    
    print()
    print("=" * 60)
    
    # Test connection if keys are set
    if url and anon_key and len(anon_key) > 100:
        print("\n🧪 Testing Supabase connection...")
        try:
            from supabase import create_client
            client = create_client(url, anon_key)
            
            # Try a simple query
            response = client.table("users").select("id").limit(1).execute()
            print("✅ Connection successful!")
            print(f"   Successfully connected to Supabase")
            
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            print("\n💡 Possible solutions:")
            print("   1. Verify your API keys are correct")
            print("   2. Check if your Supabase project is active")
            print("   3. Make sure the 'users' table exists")
            print("   4. Check your internet connection")
    else:
        print("\n⚠️  Cannot test connection - credentials not properly set")
        print("\n📚 Next steps:")
        print("   1. Go to: https://supabase.com/dashboard")
        print("   2. Select your project")
        print("   3. Go to Settings → API")
        print("   4. Copy your URL and keys to the .env file")
        print("   5. Run this script again to test")
    
    print()

if __name__ == "__main__":
    check_supabase_config()

