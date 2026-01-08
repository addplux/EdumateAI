from sqlalchemy import Column, String, DateTime, Boolean, Text, Integer, Float, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Course(Base):
    __tablename__ = "courses"
    
    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    instructor_id = Column(String, ForeignKey("users.id"), nullable=True)
    category = Column(String, nullable=False)  # math, science, language, etc.
    difficulty_level = Column(String, default="beginner")
    estimated_duration = Column(Integer, default=0)  # in minutes
    price = Column(Float, default=0.0)
    is_free = Column(Boolean, default=True)
    is_published = Column(Boolean, default=False)
    thumbnail_url = Column(String, nullable=True)
    tags = Column(JSON, nullable=True)  # Array of tags
    prerequisites = Column(JSON, nullable=True)  # Array of course IDs
    learning_objectives = Column(JSON, nullable=True)  # Array of objectives
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    lessons = relationship("Lesson", back_populates="course", cascade="all, delete-orphan")
    enrollments = relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")

class Lesson(Base):
    __tablename__ = "lessons"
    
    id = Column(String, primary_key=True, index=True)
    course_id = Column(String, ForeignKey("courses.id"), nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    content = Column(Text, nullable=True)  # Main lesson content
    video_url = Column(String, nullable=True)
    audio_url = Column(String, nullable=True)
    duration = Column(Integer, default=0)  # in minutes
    order_index = Column(Integer, default=0)
    lesson_type = Column(String, default="video")  # video, text, quiz, exercise
    type = Column(String, default="video")  # Alias for lesson_type
    is_published = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # YouTube Video Metadata
    video_id = Column(String, nullable=True)  # YouTube video ID
    video_title = Column(String, nullable=True)
    video_description = Column(Text, nullable=True)
    video_thumbnail = Column(String, nullable=True)
    video_duration = Column(Integer, nullable=True)  # in seconds
    video_channel = Column(String, nullable=True)
    video_view_count = Column(Integer, nullable=True)
    video_like_count = Column(Integer, nullable=True)
    
    # Archive old videos when updating
    archived_video_id = Column(String, nullable=True)
    archived_video_title = Column(String, nullable=True)
    archived_at = Column(DateTime, nullable=True)
    
    # Relationships
    course = relationship("Course", back_populates="lessons")
    progress = relationship("LessonProgress", back_populates="lesson", cascade="all, delete-orphan")
    quiz_questions = relationship("QuizQuestion", back_populates="lesson", cascade="all, delete-orphan")

class QuizQuestion(Base):
    __tablename__ = "quiz_questions"
    
    id = Column(String, primary_key=True, index=True)
    lesson_id = Column(String, ForeignKey("lessons.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    question_type = Column(String, default="multiple_choice")  # multiple_choice, true_false, fill_blank
    options = Column(JSON, nullable=True)  # For multiple choice options
    correct_answer = Column(JSON, nullable=False)  # Can be string or array
    explanation = Column(Text, nullable=True)
    points = Column(Integer, default=1)
    order_index = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    lesson = relationship("Lesson", back_populates="quiz_questions")
    user_answers = relationship("UserAnswer", back_populates="question", cascade="all, delete-orphan")



















