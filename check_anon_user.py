
import asyncio
import sys
import os

# Add backend directory to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.services.supabase_service import SupabaseService
from app.core.config import settings

async def check_anonymous_user():
    print(f"Checking for 'anonymous' user in database...")
    service = SupabaseService()
    
    try:
        user = await service.get_user_by_id("anonymous")
        if user:
            print("✅ 'anonymous' user FOUND in database.")
            print(user)
        else:
            print("❌ 'anonymous' user NOT FOUND in database.")
            
            # Create it if it doesn't exist
            print("Creating 'anonymous' user...")
            new_user = {
                "id": "anonymous",
                "email": "anonymous@example.com",
                "username": "anonymous",
                "full_name": "Anonymous User",
                "is_active": True,
                "role": "user"
            }
            created = await service.create_user(new_user)
            if created:
                print("✅ 'anonymous' user CREATED successfully.")
            else:
                print("❌ Failed to create 'anonymous' user.")
                
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    asyncio.run(check_anonymous_user())
