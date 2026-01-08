from sqlalchemy import create_engine, MetaData
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.services.supabase_service import supabase_service

# Database URL from environment (optional for Supabase client)
DATABASE_URL = getattr(settings, 'DATABASE_URL', None)

# Create SQLAlchemy engine (only if DATABASE_URL is provided and valid)
engine = None
SessionLocal = None
Base = None

# Skip SQLAlchemy if using Supabase client
if DATABASE_URL and not DATABASE_URL.startswith("postgresql://placeholder") and not DATABASE_URL.startswith("postgresql://postgres:your-password"):
    try:
        engine = create_engine(DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        Base = declarative_base()
    except Exception as e:
        print(f"⚠️  SQLAlchemy engine creation failed: {e}")
        print("📝 Using Supabase client instead")
else:
    print("📝 Using Supabase client for database operations")

# Create Base class for models (fallback)
if Base is None:
    Base = declarative_base()

# Metadata for table creation
metadata = MetaData()

async def init_db():
    """Initialize database tables"""
    # Test Supabase connection first
    if supabase_service.supabase:
        try:
            is_connected = await supabase_service.test_connection()
            if is_connected:
                print("✅ Supabase client connected successfully")
                return
        except Exception as e:
            print(f"⚠️  Supabase connection test failed: {e}")
    
    # Fallback to SQLAlchemy if available
    if engine:
        try:
            with engine.connect() as conn:
                Base.metadata.create_all(bind=engine)
                print("✅ Database tables created successfully")
        except Exception as e:
            print(f"⚠️  Database connection failed: {e}")
            print("📝 Note: Set up your database URL in .env file to enable database features")
    else:
        print("📝 Using Supabase client for database operations")

def get_db():
    """Dependency to get database session"""
    if SessionLocal:
        try:
            db = SessionLocal()
            try:
                yield db
            finally:
                db.close()
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"⚠️  Database not available: {e}")
            # Don't yield None - raise an exception that can be caught
            # or use a sentinel object that endpoints can check
            yield None
    else:
        # Return None if using Supabase client
        yield None

def is_db_available():
    """Check if SQLAlchemy database is available"""
    return SessionLocal is not None

