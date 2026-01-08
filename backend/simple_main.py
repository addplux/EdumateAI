"""
Simple backend server focused on Programming Q&A functionality.
This version bypasses Supabase dependencies for easier testing.
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
import os

# Set the Gemini API key
os.environ["GEMINI_API_KEY"] = "AIzaSyBXlGVJrDGz_0n2ab9z96-FdXCsbR8aaPA"

# Import our Programming Q&A service
from app.services.programming_qa_service import programming_qa_service

# Create FastAPI app
app = FastAPI(
    title="Programming Q&A Backend",
    version="1.0.0",
    description="AI-powered Programming Q&A with Gemini"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    allow_headers=["*"],
)

# Request/Response models
class ProgrammingQuestionRequest(BaseModel):
    question: str
    context: Optional[str] = None

class CodeReviewRequest(BaseModel):
    code_snippet: str
    language: str = "python"

class ConceptExplanationRequest(BaseModel):
    concept: str
    language: str = "python"

class ProgrammingResponse(BaseModel):
    response: str
    question: Optional[str] = None
    context: Optional[str] = None
    model: Optional[str] = None
    timestamp: Optional[str] = None
    error: Optional[str] = None

# API Endpoints
@app.get("/")
async def root():
    return {
        "message": "Programming Q&A Backend with Gemini",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "Programming Q&A service is running",
        "version": "1.0.0"
    }

@app.post("/api/v1/programming-qa/ask", response_model=ProgrammingResponse)
async def ask_programming_question(request: ProgrammingQuestionRequest):
    """Ask a programming question and get an AI-generated response."""
    try:
        result = await programming_qa_service.ask_programming_question(
            question=request.question,
            context=request.context
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result["error"]
            )
        
        return ProgrammingResponse(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process programming question"
        )

@app.post("/api/v1/programming-qa/review-code", response_model=ProgrammingResponse)
async def review_code(request: CodeReviewRequest):
    """Get code review and suggestions for a code snippet."""
    try:
        result = await programming_qa_service.get_programming_suggestions(
            code_snippet=request.code_snippet,
            language=request.language
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result["error"]
            )
        
        return ProgrammingResponse(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to review code"
        )

@app.post("/api/v1/programming-qa/explain-concept", response_model=ProgrammingResponse)
async def explain_concept(request: ConceptExplanationRequest):
    """Get an explanation of a programming concept with examples."""
    try:
        result = await programming_qa_service.explain_concept(
            concept=request.concept,
            language=request.language
        )
        
        if "error" in result:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=result["error"]
            )
        
        return ProgrammingResponse(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to explain concept"
        )

@app.get("/api/v1/programming-qa/health")
async def programming_qa_health():
    """Health check for the Programming Q&A service."""
    try:
        if not programming_qa_service.model:
            return {
                "status": "unhealthy",
                "message": "Gemini model not initialized",
                "service": "programming_qa"
            }
        
        return {
            "status": "healthy",
            "message": "Programming Q&A service is running with Gemini",
            "service": "programming_qa",
            "model": programming_qa_service.model_name
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "message": str(e),
            "service": "programming_qa"
        }

if __name__ == "__main__":
    import uvicorn
    print("🚀 Starting Programming Q&A Backend with Gemini...")
    print("📡 API will be available at: http://localhost:8000")
    print("📚 Programming Q&A endpoints:")
    print("   POST /api/v1/programming-qa/ask")
    print("   POST /api/v1/programming-qa/review-code")
    print("   POST /api/v1/programming-qa/explain-concept")
    print("   GET  /api/v1/programming-qa/health")
    print("🔗 API Documentation: http://localhost:8000/docs")
    
    uvicorn.run(
        "simple_main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
