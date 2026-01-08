from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.core.config import settings
from app.core.database import init_db
from app.api.v1.api import api_router
from app.core.supabase_client import get_supabase_client
from app.tasks.video_updater import video_updater
import logging

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Security scheme
security = HTTPBearer()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("🚀 Starting Learning App Backend...")
    await init_db()
    
    # Start video updater task
    if settings.YOUTUBE_UPDATE_ENABLED:
        try:
            video_updater.start()
            logger.info("✅ YouTube video updater initialized")
        except Exception as e:
            logger.error(f"❌ Failed to start video updater: {e}")
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down Learning App Backend...")
    
    # Stop video updater
    if settings.YOUTUBE_UPDATE_ENABLED:
        try:
            video_updater.stop()
            logger.info("✅ Video updater stopped")
        except Exception as e:
            logger.error(f"❌ Error stopping video updater: {e}")

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    description="Learning App Backend with AI Tutoring",
    lifespan=lifespan
)

# CORS middleware - Allow all for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for development
    allow_credentials=False,  # Set to False when using allow_origins=["*"]
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(api_router, prefix="/api/v1")

@app.get("/")
async def root():
    return {
        "message": "Learning App Backend API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "Learning App Backend is running",
        "version": "1.0.0",
        "database": "checking..."
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )

