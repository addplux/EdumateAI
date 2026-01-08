
import asyncio
import os
import sys
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from app.services.supabase_service import supabase_service
from app.core.config import settings

async def inspect_database():
    print("🔍 Inspecting Database Content...\n")
    
    if not settings.SUPABASE_URL or not settings.SUPABASE_ANON_KEY:
        print("❌ Supabase credentials missing")
        return

    if not await supabase_service.test_connection():
        print("❌ Could not connect to Supabase")
        return

    client = supabase_service.supabase
    
    tables = ['users', 'courses', 'lessons', 'video_progress', 'study_sessions', 'quiz_questions']
    
    for table in tables:
        print(f"📋 Table: {table}")
        try:
            # Get count
            count_res = client.table(table).select('count', count='exact').execute()
            count = count_res.count
            print(f"   Count: {count} records")
            
            if count > 0:
                # Get sample data (first 2 records)
                data_res = client.table(table).select('*').limit(2).execute()
                print(f"   Sample Data (first 2):")
                print(json.dumps(data_res.data, indent=3, default=str))
            else:
                print("   (Empty)")
                
        except Exception as e:
            print(f"   ⚠️ Error accessing table: {e}")
        print("-" * 50)

if __name__ == "__main__":
    asyncio.run(inspect_database())
