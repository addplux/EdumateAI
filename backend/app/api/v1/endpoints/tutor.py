from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.tutor import ChatSession, ChatMessage, AIResponse, TutoringSession
from app.api.v1.endpoints.auth import get_current_user, get_current_user_optional
from app.schemas.tutor import (
    ChatSessionCreate, ChatSessionResponse, ChatMessageCreate, 
    ChatMessageResponse, AIResponseRequest, AIResponse as AIResponseSchema,
    TutoringSessionCreate, TutoringSessionResponse
)
from app.services.ai_service import ai_service
from typing import List, Optional, Dict, Any
from datetime import datetime
import json
import uuid

router = APIRouter()

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket

    def disconnect(self, session_id: str):
        if session_id in self.active_connections:
            del self.active_connections[session_id]

    async def send_message(self, session_id: str, message: dict):
        if session_id in self.active_connections:
            await self.active_connections[session_id].send_text(json.dumps(message))

manager = ConnectionManager()

@router.post("/chat/sessions", response_model=ChatSessionResponse)
async def create_chat_session(
    session_data: ChatSessionCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new chat session"""
    user_id = current_user["user_id"]
    
    chat_session = ChatSession(
        user_id=user_id,
        title=session_data.title,
        course_id=session_data.course_id,
        lesson_id=session_data.lesson_id
    )
    
    db.add(chat_session)
    db.commit()
    db.refresh(chat_session)
    
    return chat_session

@router.get("/chat/sessions", response_model=List[ChatSessionResponse])
async def get_chat_sessions(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's chat sessions"""
    user_id = current_user["user_id"]
    
    sessions = db.query(ChatSession).filter(
        ChatSession.user_id == user_id
    ).order_by(ChatSession.updated_at.desc()).all()
    
    return sessions

@router.get("/chat/sessions/{session_id}", response_model=ChatSessionResponse)
async def get_chat_session(
    session_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific chat session"""
    user_id = current_user["user_id"]
    
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    return session

@router.get("/chat/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
async def get_chat_messages(
    session_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get messages for a chat session"""
    user_id = current_user["user_id"]
    
    # Check if user owns the session
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    messages = db.query(ChatMessage).filter(
        ChatMessage.session_id == session_id
    ).order_by(ChatMessage.created_at.asc()).all()
    
    return messages

@router.post("/chat/sessions/{session_id}/messages", response_model=ChatMessageResponse)
async def send_message(
    session_id: str,
    message_data: ChatMessageCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Send a message in a chat session"""
    user_id = current_user["user_id"]
    
    # Check if user owns the session (only if database is available)
    session = None
    if db is not None:
        try:
            session = db.query(ChatSession).filter(
                ChatSession.id == session_id,
                ChatSession.user_id == user_id
            ).first()
            
            if not session:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Chat session not found"
                )
            
            # Create user message
            user_message = ChatMessage(
                session_id=session_id,
                user_id=user_id,
                content=message_data.content,
                message_type=message_data.message_type,
                message_metadata=message_data.message_metadata,
                is_from_user=True
            )
            
            db.add(user_message)
            db.commit()
            db.refresh(user_message)
        except HTTPException:
            raise
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Error saving user message to database: {e}")
            # Continue without saving to database
            session = None
    else:
        # Database not available - create a mock session object
        class MockSession:
            def __init__(self):
                self.id = session_id
                self.user_id = user_id
                self.course_id = None
                self.lesson_id = None
        
        session = MockSession()
    
    # Generate AI response
    try:
        # Get context from session (only if database is available)
        context = {}
        difficulty_level = "beginner"
        
        if db is not None:
            try:
                if session.course_id:
                    from app.models.course import Course
                    course = db.query(Course).filter(Course.id == session.course_id).first()
                    if course:
                        context["course_title"] = course.title
                        context["course_category"] = course.category
                
                if session.lesson_id:
                    from app.models.course import Lesson
                    lesson = db.query(Lesson).filter(Lesson.id == session.lesson_id).first()
                    if lesson:
                        context["lesson_title"] = lesson.title
                
                # Get user's learning goals
                from app.models.user import User
                user = db.query(User).filter(User.id == user_id).first()
                if user:
                    if user.learning_goals:
                        context["learning_goals"] = user.learning_goals
                    difficulty_level = user.difficulty_level or "beginner"
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.warning(f"Error querying database for context: {e}")
                # Continue with empty context
        
        # Generate AI response (works even without database)
        ai_response_data = await ai_service.generate_tutor_response(
            user_message=message_data.content,
            context=context,
            subject=context.get("course_category"),
            difficulty_level=difficulty_level
        )
        
        # Save to database only if available
        if db is not None:
            try:
                # Create AI message
                ai_message = ChatMessage(
                    session_id=session_id,
                    user_id=user_id,
                    content=ai_response_data["response"],
                    message_type="text",
                    is_from_user=False
                )
                
                db.add(ai_message)
                
                # Save AI response metadata
                ai_response_record = AIResponse(
                    user_id=user_id,
                    session_id=session_id,
                    prompt=message_data.content,
                    response=ai_response_data["response"],
                    model_used=ai_response_data.get("model_used", "unknown"),
                    tokens_used=ai_response_data.get("tokens_used"),
                    response_time_ms=ai_response_data.get("response_time_ms")
                )
                
                db.add(ai_response_record)
                
                # Update session timestamp
                session.updated_at = datetime.utcnow()
                
                db.commit()
                db.refresh(ai_message)
                
                return ai_message
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Error saving AI response to database: {e}")
                # Return response even if database save fails
                return ChatMessage(
                    id=str(uuid.uuid4()),
                    session_id=session_id,
                    user_id=user_id,
                    content=ai_response_data["response"],
                    message_type="text",
                    is_from_user=False,
                    created_at=datetime.utcnow()
                )
        else:
            # Database not available - return response without saving
            return ChatMessage(
                id=str(uuid.uuid4()),
                session_id=session_id,
                user_id=user_id,
                content=ai_response_data["response"],
                message_type="text",
                is_from_user=False,
                created_at=datetime.utcnow()
            )
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error generating AI response: {e}")
        
        # If AI fails, send helpful error message
        error_content = "I apologize, but I'm having trouble processing your request right now. Please try again later or rephrase your question."
        
        if db is not None:
            try:
                error_message = ChatMessage(
                    session_id=session_id,
                    user_id=user_id,
                    content=error_content,
                    message_type="text",
                    is_from_user=False
                )
                
                db.add(error_message)
                db.commit()
                db.refresh(error_message)
                
                return error_message
            except Exception as db_error:
                logger.error(f"Error saving error message to database: {db_error}")
                # Return error message even if database save fails
                return ChatMessage(
                    id=str(uuid.uuid4()),
                    session_id=session_id,
                    user_id=user_id,
                    content=error_content,
                    message_type="text",
                    is_from_user=False,
                    created_at=datetime.utcnow()
                )
        else:
            # Database not available - return error message
            return ChatMessage(
                id=str(uuid.uuid4()),
                session_id=session_id,
                user_id=user_id,
                content=error_content,
                message_type="text",
                is_from_user=False,
                created_at=datetime.utcnow()
            )

@router.websocket("/chat/sessions/{session_id}/ws")
async def websocket_chat(
    websocket: WebSocket,
    session_id: str,
    db: Session = Depends(get_db)
):
    """WebSocket endpoint for real-time chat"""
    await manager.connect(websocket, session_id)
    
    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Process message (similar to send_message endpoint)
            # This would include the same AI response logic
            
            # Send response back to client
            await manager.send_message(session_id, {
                "type": "message",
                "content": "AI response here",
                "timestamp": datetime.utcnow().isoformat()
            })
            
    except WebSocketDisconnect:
        manager.disconnect(session_id)

@router.post("/tutoring/sessions", response_model=TutoringSessionResponse)
async def create_tutoring_session(
    session_data: TutoringSessionCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new tutoring session"""
    user_id = current_user["user_id"]
    
    tutoring_session = TutoringSession(
        user_id=user_id,
        subject=session_data.subject,
        topic=session_data.topic,
        difficulty_level=session_data.difficulty_level,
        session_type=session_data.session_type
    )
    
    db.add(tutoring_session)
    db.commit()
    db.refresh(tutoring_session)
    
    return tutoring_session

@router.get("/tutoring/sessions", response_model=List[TutoringSessionResponse])
async def get_tutoring_sessions(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's tutoring sessions"""
    user_id = current_user["user_id"]
    
    sessions = db.query(TutoringSession).filter(
        TutoringSession.user_id == user_id
    ).order_by(TutoringSession.started_at.desc()).all()
    
    return sessions

@router.put("/tutoring/sessions/{session_id}")
async def update_tutoring_session(
    session_id: str,
    status: Optional[str] = None,
    notes: Optional[str] = None,
    satisfaction_rating: Optional[int] = None,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a tutoring session"""
    user_id = current_user["user_id"]
    
    session = db.query(TutoringSession).filter(
        TutoringSession.id == session_id,
        TutoringSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tutoring session not found"
        )
    
    if status:
        session.status = status
        if status == "completed":
            session.ended_at = datetime.utcnow()
            if session.started_at:
                duration = (session.ended_at - session.started_at).total_seconds() / 60
                session.duration_minutes = int(duration)
    
    if notes is not None:
        session.notes = notes
    
    if satisfaction_rating is not None:
        session.satisfaction_rating = satisfaction_rating
    
    db.commit()
    
    return {"message": "Session updated successfully"}

@router.post("/ai/chat", response_model=AIResponseSchema)
async def chat_with_ai(
    request: AIResponseRequest,
    current_user: dict = Depends(get_current_user_optional),
    db: Session = Depends(get_db)
):
    """Direct AI chat without session management - works for anonymous users"""
    user_id = current_user.get("user_id", "anonymous")
    
    try:
        # Generate AI response directly
        response_data = await ai_service.generate_tutor_response(
            user_message=request.message,
            context=request.context,
            subject=request.subject,
            difficulty_level=request.difficulty_level or "beginner"
        )
        
        # Return the AI response (works even if fallback is used)
        # The response_data may contain an "error" field, but we still return it
        # so the frontend can handle fallback responses gracefully
        return AIResponseSchema(**response_data)
        
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error in AI chat endpoint: {e}")
        
        # Return a helpful error response instead of raising exception
        return AIResponseSchema(
            response=f"I'm CodeMate, your AI coding tutor! I'm experiencing a temporary issue. Please try again in a moment.\n\nError: {str(e)[:100]}",
            model_used="fallback",
            error=str(e)[:200],
            timestamp=datetime.utcnow().isoformat()
        )

@router.delete("/chat/sessions/{session_id}")
async def delete_chat_session(
    session_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a chat session"""
    user_id = current_user["user_id"]
    
    session = db.query(ChatSession).filter(
        ChatSession.id == session_id,
        ChatSession.user_id == user_id
    ).first()
    
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found"
        )
    
    # Mark as inactive instead of deleting
    session.is_active = False
    db.commit()
    
    return {"message": "Chat session deleted successfully"}





