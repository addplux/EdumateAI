"""
Database Migration Script
Adds video metadata columns to lessons table in Supabase
"""

from app.core.database import SessionLocal
from sqlalchemy import text
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def run_migration():
    """Run database migration to add video metadata columns"""
    db = SessionLocal()
    
    try:
        logger.info("🔄 Starting database migration...")
        
        # SQL migration script
        migration_sql = """
        -- Add video metadata columns
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS video_id VARCHAR;
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS video_title VARCHAR;
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS video_description TEXT;
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS video_thumbnail VARCHAR;
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS video_duration INTEGER;
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS video_channel VARCHAR;
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS video_view_count INTEGER;
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS video_like_count INTEGER;
        
        -- Add archive columns
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS archived_video_id VARCHAR;
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS archived_video_title VARCHAR;
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS archived_at TIMESTAMP;
        
        -- Add type column (alias for lesson_type)
        ALTER TABLE lessons ADD COLUMN IF NOT EXISTS type VARCHAR DEFAULT 'video';
        """
        
        # Execute migration
        for statement in migration_sql.split(';'):
            statement = statement.strip()
            if statement:
                logger.info(f"Executing: {statement[:50]}...")
                db.execute(text(statement))
        
        db.commit()
        logger.info("✅ Database migration completed successfully!")
        
        # Verify columns were added
        result = db.execute(text("""
            SELECT column_name 
            FROM information_schema.columns 
            WHERE table_name = 'lessons' 
            AND column_name IN ('video_id', 'video_title', 'archived_at', 'type')
        """))
        
        columns = [row[0] for row in result]
        logger.info(f"✅ Verified columns: {', '.join(columns)}")
        
    except Exception as e:
        logger.error(f"❌ Migration failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    run_migration()
