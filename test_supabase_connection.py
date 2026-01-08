
import asyncio
import os
import sys
from dotenv import load_dotenv

# Add backend directory to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

# Load environment variables
load_dotenv(os.path.join(os.getcwd(), 'backend', '.env'))

from app.services.supabase_service import supabase_service
from app.core.config import settings

async def test_supabase():
    print("🧪 Testing Supabase Connection...")
    print(f"   URL: {settings.SUPABASE_URL}")
    print(f"   Key: {settings.SUPABASE_ANON_KEY[:10]}..." if settings.SUPABASE_ANON_KEY else "   Key: Not set")
    
    if not settings.SUPABASE_URL or not settings.SUPABASE_ANON_KEY:
        print("❌ Supabase credentials missing in .env file")
        return

    # Test connection
    is_connected = await supabase_service.test_connection()
    
    if is_connected:
        print("✅ Connection successful!")
        
        # Try to fetch users
        print("\n🔍 Attempting to fetch users...")
        try:
            # We can't access supabase client directly as it's private, but we can use the service methods
            # Let's try to get a user if we know an ID, or just check the service state
            if supabase_service.supabase:
                print("   Supabase client is initialized.")
                
                # Try to list users (admin only usually, but let's see if we can get public profile data if table exists)
                try:
                    # Using the underlying client for a raw query to check table existence/access
                    response = supabase_service.supabase.table('users').select('count', count='exact').execute()
                    print(f"   Found {response.count} users in 'users' table.")
                except Exception as e:
                    print(f"   ⚠️ Could not count users (might be RLS or table missing): {e}")
            else:
                print("❌ Supabase client is None despite connection test passing?")
                
        except Exception as e:
            print(f"❌ Error fetching data: {e}")
    else:
        print("❌ Connection failed.")

if __name__ == "__main__":
    asyncio.run(test_supabase())
