"""
Add video metadata columns to local database
"""
import sqlite3
import os

# Path to local database
DB_PATH = os.path.join(os.path.dirname(__file__), 'local.db')

print(f"📁 Database: {DB_PATH}")

if not os.path.exists(DB_PATH):
    print("❌ local.db not found. Please run init_db_standalone.py first.")
    exit(1)

# Connect to database
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("🔄 Adding video metadata columns...")

try:
    # Add video metadata columns
    columns_to_add = [
        ("video_id", "VARCHAR"),
        ("video_title", "VARCHAR"),
        ("video_description", "TEXT"),
        ("video_thumbnail", "VARCHAR"),
        ("video_duration", "INTEGER"),
        ("video_channel", "VARCHAR"),
        ("video_view_count", "INTEGER"),
        ("video_like_count", "INTEGER"),
        ("archived_video_id", "VARCHAR"),
        ("archived_video_title", "VARCHAR"),
        ("archived_at", "TIMESTAMP"),
        ("type", "VARCHAR DEFAULT 'video'"),
    ]
    
    for column_name, column_type in columns_to_add:
        try:
            cursor.execute(f"ALTER TABLE lessons ADD COLUMN {column_name} {column_type}")
            print(f"  ✅ Added column: {column_name}")
        except sqlite3.OperationalError as e:
            if "duplicate column name" in str(e).lower():
                print(f"  ⏭️  Column already exists: {column_name}")
            else:
                raise
    
    conn.commit()
    print("\n✅ Local database migration completed!")
    
    # Verify columns
    cursor.execute("PRAGMA table_info(lessons)")
    columns = cursor.fetchall()
    print(f"\n📊 Lessons table now has {len(columns)} columns:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
except Exception as e:
    print(f"❌ Error: {e}")
    conn.rollback()
finally:
    conn.close()
