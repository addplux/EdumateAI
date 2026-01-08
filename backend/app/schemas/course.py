from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

class CourseBase(BaseModel):
    title: str
    description: Optional[str] = None
    category: str
    difficulty_level: str = "beginner"
    estimated_duration: int = 0
    price: float = 0.0
    is_free: bool = True
    thumbnail_url: Optional[str] = None
    tags: Optional[List[str]] = None
    prerequisites: Optional[List[str]] = None
    learning_objectives: Optional[List[str]] = None

class CourseCreate(CourseBase):
    pass

class CourseUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    difficulty_level: Optional[str] = None
    estimated_duration: Optional[int] = None
    price: Optional[float] = None
    is_free: Optional[bool] = None
    thumbnail_url: Optional[str] = None
    tags: Optional[List[str]] = None
    prerequisites: Optional[List[str]] = None
    learning_objectives: Optional[List[str]] = None
    is_published: Optional[bool] = None

class CourseResponse(CourseBase):
    id: str
    instructor_id: Optional[str] = None
    is_published: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class LessonBase(BaseModel):
    title: str
    description: Optional[str] = None
    content: Optional[str] = None
    video_url: Optional[str] = None
    audio_url: Optional[str] = None
    duration: int = 0
    order_index: int = 0
    lesson_type: str = "video"

class LessonCreate(LessonBase):
    course_id: str

class LessonUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    video_url: Optional[str] = None
    audio_url: Optional[str] = None
    duration: Optional[int] = None
    order_index: Optional[int] = None
    lesson_type: Optional[str] = None
    is_published: Optional[bool] = None

class LessonResponse(LessonBase):
    id: str
    course_id: str
    is_published: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class QuizQuestionBase(BaseModel):
    question_text: str
    question_type: str = "multiple_choice"
    options: Optional[List[str]] = None
    correct_answer: Any
    explanation: Optional[str] = None
    points: int = 1
    order_index: int = 0

class QuizQuestionCreate(QuizQuestionBase):
    lesson_id: str

class QuizQuestionUpdate(BaseModel):
    question_text: Optional[str] = None
    question_type: Optional[str] = None
    options: Optional[List[str]] = None
    correct_answer: Optional[Any] = None
    explanation: Optional[str] = None
    points: Optional[int] = None
    order_index: Optional[int] = None

class QuizQuestionResponse(QuizQuestionBase):
    id: str
    lesson_id: str
    created_at: datetime

    class Config:
        from_attributes = True



















