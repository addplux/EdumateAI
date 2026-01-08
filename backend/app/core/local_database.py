from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.database import Base
import os

# Create a local SQLite database file in backend directory
import pathlib
BACKEND_DIR = pathlib.Path(__file__).parent.parent.parent
LOCAL_DB_FILE = BACKEND_DIR / "local.db"
LOCAL_DATABASE_URL = f"sqlite:///{LOCAL_DB_FILE}"

engine = create_engine(
    LOCAL_DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_local_db():
    """Initialize local database tables"""
    # Import models to ensure they are registered with Base
    from app.models.user import User
    from app.models.progress import VideoProgress, Enrollment, LessonProgress
    from app.models.course import Course, Lesson
    
    Base.metadata.create_all(bind=engine)
    print(f"✅ Local SQLite database initialized at {LOCAL_DB_FILE}")

def get_local_db():
    """Dependency to get local database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
