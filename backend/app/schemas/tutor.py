from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class ChatMessageBase(BaseModel):
    content: str
    message_type: str = "text"
    message_metadata: Optional[Dict[str, Any]] = None

class ChatMessageCreate(ChatMessageBase):
    session_id: str

class ChatMessageResponse(ChatMessageBase):
    id: str
    session_id: str
    user_id: str
    is_from_user: bool
    created_at: datetime

    class Config:
        from_attributes = True

class ChatSessionBase(BaseModel):
    title: Optional[str] = None
    course_id: Optional[str] = None
    lesson_id: Optional[str] = None

class ChatSessionCreate(ChatSessionBase):
    pass

class ChatSessionResponse(ChatSessionBase):
    id: str
    user_id: str
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ChatSessionWithMessages(ChatSessionResponse):
    messages: List[ChatMessageResponse] = []

class TutoringSessionBase(BaseModel):
    subject: str
    topic: Optional[str] = None
    difficulty_level: str = "beginner"
    session_type: str = "general"

class TutoringSessionCreate(TutoringSessionBase):
    pass

class TutoringSessionUpdate(BaseModel):
    subject: Optional[str] = None
    topic: Optional[str] = None
    difficulty_level: Optional[str] = None
    session_type: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None
    satisfaction_rating: Optional[int] = None

class TutoringSessionResponse(TutoringSessionBase):
    id: str
    user_id: str
    status: str
    started_at: datetime
    ended_at: Optional[datetime] = None
    duration_minutes: int
    notes: Optional[str] = None
    satisfaction_rating: Optional[int] = None

    class Config:
        from_attributes = True

class AIResponseRequest(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None
    subject: Optional[str] = None
    difficulty_level: str = "beginner"

class AIResponse(BaseModel):
    response: str
    model_used: str
    tokens_used: Optional[Dict[str, int]] = None
    response_time_ms: Optional[int] = None
    error: Optional[str] = None





