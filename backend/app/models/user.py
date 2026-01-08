from sqlalchemy import Column, String, DateTime, Boolean, Text, Integer
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, index=True)  # Supabase UUID
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=True)
    full_name = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_premium = Column(Boolean, default=False)
    learning_goals = Column(Text, nullable=True)  # JSON string
    preferred_language = Column(String, default="en")
    timezone = Column(String, default="UTC")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)

    # Learning preferences
    difficulty_level = Column(String, default="beginner")  # beginner, intermediate, advanced
    learning_style = Column(String, default="visual")  # visual, auditory, kinesthetic, reading
    daily_goal_minutes = Column(Integer, default=30)
    streak_days = Column(Integer, default=0)
    total_study_time = Column(Integer, default=0)  # in minutes

















