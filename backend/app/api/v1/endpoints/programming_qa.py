"""
Programming Q&A API endpoints for AI-powered programming assistance.
"""

from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
from datetime import datetime

from app.services.programming_qa_service import programming_qa_service
from app.api.v1.endpoints.auth import get_current_user_optional

logger = logging.getLogger(__name__)

router = APIRouter()



class ProgrammingQuestionRequest(BaseModel):
    """Request model for programming questions."""
    question: str
    context: Optional[str] = None

class CodeReviewRequest(BaseModel):
    """Request model for code review."""
    code_snippet: str
    language: str = "python"

class ConceptExplanationRequest(BaseModel):
    """Request model for concept explanation."""
    concept: str
    language: str = "python"

class ProgrammingResponse(BaseModel):
    """Response model for programming Q&A."""
    response: str
    question: Optional[str] = None
    context: Optional[str] = None
    model: Optional[str] = None
    timestamp: Optional[str] = None
    error: Optional[str] = None

@router.post("/ask", response_model=ProgrammingResponse)
async def ask_programming_question(
    request: ProgrammingQuestionRequest,
    current_user: dict = Depends(get_current_user_optional)
):
    """
    Ask a programming question and get an AI-generated response.
    
    This endpoint allows users to ask programming-related questions and receive
    intelligent responses from the AI tutor.
    """
    try:
        logger.info(f"Processing programming question from user {current_user.get('user_id', 'anonymous')}")
        
        result = await programming_qa_service.ask_programming_question(
            question=request.question,
            context=request.context
        )
        
        # Return the result even if it has an error field (fallback responses are valid)
        # Only raise exception for actual service failures, not fallback responses
        if "error" in result and "fallback" not in result:
            # This is a real error, not a fallback response
            logger.error(f"Service error: {result.get('error')}")
            # Still return a response instead of raising exception
            return ProgrammingResponse(**result)
        
        # Return the response (includes fallback responses which are valid)
        return ProgrammingResponse(**result)
        
    except Exception as e:
        logger.error(f"Error in ask_programming_question endpoint: {e}")
        # Return a fallback response instead of raising exception
        return ProgrammingResponse(
            response=programming_qa_service._get_fallback_programming_response(
                request.question, 
                request.context
            ),
            question=request.question,
            context=request.context,
            model="fallback",
            error=str(e)[:200],
            timestamp=datetime.now().isoformat() if hasattr(datetime, 'now') else None
        )

@router.post("/review-code", response_model=ProgrammingResponse)
async def review_code(
    request: CodeReviewRequest,
    current_user: dict = Depends(get_current_user_optional)
):
    """
    Get code review and suggestions for a code snippet.
    
    This endpoint analyzes code and provides suggestions for improvement,
    best practices, and potential issues.
    """
    try:
        logger.info(f"Processing code review request from user {current_user.get('user_id', 'anonymous')}")
        
        result = await programming_qa_service.get_programming_suggestions(
            code_snippet=request.code_snippet,
            language=request.language
        )
        
        # Return the result even if it has an error field (fallback responses are valid)
        return ProgrammingResponse(**result)
        
    except Exception as e:
        logger.error(f"Error in review_code endpoint: {e}")
        # Return a fallback response instead of raising exception
        return ProgrammingResponse(
            response=programming_qa_service._get_fallback_code_review_response(
                request.code_snippet,
                request.language
            ),
            question=None,
            context=None,
            model="fallback",
            error=str(e)[:200],
            timestamp=datetime.now().isoformat()
        )

@router.post("/explain-concept", response_model=ProgrammingResponse)
async def explain_concept(
    request: ConceptExplanationRequest,
    current_user: dict = Depends(get_current_user_optional)
):
    """
    Get an explanation of a programming concept with examples.
    
    This endpoint provides detailed explanations of programming concepts
    with code examples and best practices.
    """
    try:
        logger.info(f"Processing concept explanation request from user {current_user.get('user_id', 'anonymous')}")
        
        result = await programming_qa_service.explain_concept(
            concept=request.concept,
            language=request.language
        )
        
        # Return the result even if it has an error field (fallback responses are valid)
        return ProgrammingResponse(**result)
        
    except Exception as e:
        logger.error(f"Error in explain_concept endpoint: {e}")
        # Return a fallback response instead of raising exception
        return ProgrammingResponse(
            response=programming_qa_service._get_fallback_concept_explanation(
                request.concept,
                request.language
            ),
            question=None,
            context=None,
            model="fallback",
            error=str(e)[:200],
            timestamp=datetime.now().isoformat()
        )

@router.get("/health")
async def health_check():
    """
    Health check endpoint for the programming Q&A service.
    """
    try:
        # Check if the service is properly initialized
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
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "message": str(e),
            "service": "programming_qa"
        }
