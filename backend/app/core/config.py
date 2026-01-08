from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # App Configuration
    APP_NAME: str = "Learning App Backend"
    DEBUG: bool = True
    BYPASS_SUPABASE_AUTH: bool = False  # Set to False to use normal Supabase Auth authentication
    
    # Supabase Configuration
    SUPABASE_URL: str = "https://jkkmperbdkpaqecdtgrk.supabase.co"
    SUPABASE_ANON_KEY: str = "your_supabase_anon_key_here"  # Replace with your actual anon key
    SUPABASE_SERVICE_ROLE_KEY: str = "your_supabase_service_role_key_here"  # Replace with your actual service role key
    
    # JWT Configuration
    JWT_SECRET_KEY: str = "your-super-secret-jwt-key-here-make-it-long-and-random"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # AI Configuration
    OPENAI_API_KEY: str = "sk-placeholder-key"
    GEMINI_API_KEY: str = "your_gemini_api_key_here"
    NLP_PROVIDER: str = "openai"  # openai | spacy | transformers
    TRANSFORMERS_MODEL: str = "distilbert-base-uncased"
    # BERT Configuration (for semantic similarity)
    BERT_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"  # Lightweight, fast, accurate
    ENABLE_BERT: bool = True  # Enable BERT for semantic similarity
    
    # YouTube API Configuration
    YOUTUBE_API_KEY: str = "your_youtube_api_key_here"
    YOUTUBE_UPDATE_ENABLED: bool = True
    YOUTUBE_UPDATE_CRON: str = "0 2 1 * *"  # 1st of month at 2 AM
    MIN_VIDEO_VIEWS: int = 5000
    MIN_VIDEO_LIKES: int = 100
    VIDEO_SEARCH_DAYS: int = 90  # Search videos from last 90 days
    
    # Database Configuration
    DATABASE_URL: str = "postgresql://postgres:your-password@db.jkkmperbdkpaqecdtgrk.supabase.co:5432/postgres"
    
    # Redis Configuration
    REDIS_URL: str = "redis://localhost:6379"
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:8081",  # Expo web dev server
        "exp://localhost:19000",
        "exp://192.168.1.100:19000",  # Add your local IP for mobile testing
        "*"  # Allow all origins for development
    ]
    
    # Reminder Scheduling
    ENABLE_REMINDERS: bool = False
    REMINDER_CRON: str = "0 9 * * *"  # every day at 09:00
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

