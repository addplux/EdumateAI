"""
Simple script to initialize local database directly
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.getcwd(), 'backend'))

# Set minimal environment to avoid pydantic validation errors
os.environ.setdefault('SUPABASE_URL', 'http://placeholder')
os.environ.setdefault('SUPABASE_ANON_KEY', 'placeholder')
os.environ.setdefault('JWT_SECRET_KEY', 'placeholder')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import pathlib

# Import Base and models
from app.core.database import Base
from app.models.user import User
from app.models.progress import VideoProgress, Enrollment, LessonProgress
from app.models.course import Course, Lesson

# Create database
BACKEND_DIR = pathlib.Path(__file__).parent / 'backend'
LOCAL_DB_FILE = BACKEND_DIR / "local.db"
LOCAL_DATABASE_URL = f"sqlite:///{LOCAL_DB_FILE}"

print(f"Creating local database at: {LOCAL_DB_FILE}")

engine = create_engine(LOCAL_DATABASE_URL, connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=engine)

print(f"✅ Local SQLite database initialized at {LOCAL_DB_FILE}")

# Create anonymous user
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

try:
    from datetime import datetime
    
    # Check if anonymous user exists
    anon_user = db.query(User).filter(User.id == "anonymous").first()
    if anon_user:
        print("✅ 'anonymous' user already exists in local database.")
    else:
        print("Creating 'anonymous' user...")
        new_user = User(
            id="anonymous",
            email="anonymous@example.com",
            username="anonymous",
            full_name="Anonymous User",
            is_active=True,
            is_premium=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
            last_login=datetime.utcnow()
        )
        db.add(new_user)
        db.commit()
        print("✅ 'anonymous' user created successfully in local database.")
except Exception as e:
    print(f"❌ Error creating anonymous user: {e}")
    db.rollback()
finally:
    db.close()

print("\n✅ Local database setup complete!")
