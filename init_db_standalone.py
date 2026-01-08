"""
Standalone script to create local.db with required tables
Does not import any app code to avoid config validation issues
"""
from sqlalchemy import create_engine, Column, String, DateTime, Boolean, Text, Integer, Float, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import pathlib

# Create base
Base = declarative_base()

# Define minimal User model
class User(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=True)
    full_name = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_premium = Column(Boolean, default=False)
    learning_goals = Column(Text, nullable=True)
    preferred_language = Column(String, default="en")
    timezone = Column(String, default="UTC")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    difficulty_level = Column(String, default="beginner")
    learning_style = Column(String, default="visual")
    daily_goal_minutes = Column(Integer, default=30)
    streak_days = Column(Integer, default=0)
    total_study_time = Column(Integer, default=0)

# Define VideoProgress model
class VideoProgress(Base):
    __tablename__ = "video_progress"
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    video_id = Column(String, nullable=False)
    course_id = Column(String, nullable=True)
    lesson_id = Column(String, nullable=True)
    watched_percentage = Column(Float, default=0.0)
    total_duration = Column(Float, default=0.0)
    current_time = Column(Float, default=0.0)
    is_completed = Column(Boolean, default=False)
    last_watched_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    watch_count = Column(Integer, default=1)

# Create database
BACKEND_DIR = pathlib.Path(__file__).parent / 'backend'
LOCAL_DB_FILE = BACKEND_DIR / "local.db"
LOCAL_DATABASE_URL = f"sqlite:///{LOCAL_DB_FILE}"

print(f"📁 Creating local database at: {LOCAL_DB_FILE}")

engine = create_engine(LOCAL_DATABASE_URL, connect_args={"check_same_thread": False})
Base.metadata.create_all(bind=engine)

print(f"✅ Database tables created")

# Create anonymous user
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
db = SessionLocal()

try:
    # Check if anonymous user exists
    anon_user = db.query(User).filter(User.id == "anonymous").first()
    if anon_user:
        print("✅ 'anonymous' user already exists")
    else:
        print("👤 Creating 'anonymous' user...")
        import uuid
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
        print("✅ 'anonymous' user created")
except Exception as e:
    print(f"❌ Error: {e}")
    db.rollback()
finally:
    db.close()

print("\n🎉 Local database setup complete!")
print(f"📊 Database location: {LOCAL_DB_FILE}")
print("\n💡 Next steps:")
print("   1. Restart your backend server")
print("   2. Test video tracking with: python test_video_tracking.py")
