
import asyncio
import os
import sys
from dotenv import load_dotenv

# Load environment variables

import asyncio
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from app.services.supabase_service import supabase_service
from app.core.config import settings

async def test_supabase():
    print("Testing Supabase Connection...")
    print(f"   URL: {settings.SUPABASE_URL}")
    print(f"   Key: {settings.SUPABASE_ANON_KEY[:10]}..." if settings.SUPABASE_ANON_KEY else "   Key: Not set")
    
    if not settings.SUPABASE_URL or not settings.SUPABASE_ANON_KEY:
        print("Supabase credentials missing in .env file")
        return

    # Test connection
    is_connected = await supabase_service.test_connection()
    
    if is_connected:
        print("Connection successful!")
        if supabase_service.supabase:
            try:
                response = supabase_service.supabase.table('users').select('count', count='exact').execute()
                print(f"   Found {response.count} users in 'users' table.")
            except Exception as e:
                print(f"   Could not count users: {e}")
    else:
        print("Connection failed.")

if __name__ == "__main__":
    asyncio.run(test_supabase())
