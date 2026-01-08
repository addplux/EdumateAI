from sqlalchemy import Column, String, DateTime, Integer, Float, Boolean, ForeignKey, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Enrollment(Base):
    __tablename__ = "enrollments"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    course_id = Column(String, ForeignKey("courses.id"), nullable=False)
    enrolled_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    is_completed = Column(Boolean, default=False)
    progress_percentage = Column(Float, default=0.0)
    last_accessed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    user = relationship("User")
    course = relationship("Course", back_populates="enrollments")
    lesson_progress = relationship("LessonProgress", back_populates="enrollment", cascade="all, delete-orphan")

class LessonProgress(Base):
    __tablename__ = "lesson_progress"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    lesson_id = Column(String, ForeignKey("lessons.id"), nullable=False)
    enrollment_id = Column(String, ForeignKey("enrollments.id"), nullable=False)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    is_completed = Column(Boolean, default=False)
    time_spent = Column(Integer, default=0)  # in seconds
    progress_percentage = Column(Float, default=0.0)
    last_position = Column(Integer, default=0)  # For video/audio content
    
    # Relationships
    user = relationship("User")
    lesson = relationship("Lesson", back_populates="progress")
    enrollment = relationship("Enrollment", back_populates="lesson_progress")

class UserAnswer(Base):
    __tablename__ = "user_answers"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    question_id = Column(String, ForeignKey("quiz_questions.id"), nullable=False)
    answer = Column(JSON, nullable=False)  # User's answer
    is_correct = Column(Boolean, default=False)
    points_earned = Column(Integer, default=0)
    answered_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User")
    question = relationship("QuizQuestion", back_populates="user_answers")

class StudySession(Base):
    __tablename__ = "study_sessions"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    course_id = Column(String, ForeignKey("courses.id"), nullable=True)
    lesson_id = Column(String, ForeignKey("lessons.id"), nullable=True)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    ended_at = Column(DateTime(timezone=True), nullable=True)
    duration_minutes = Column(Integer, default=0)
    session_type = Column(String, default="study")  # study, quiz, exercise, review
    notes = Column(JSON, nullable=True)  # User's session notes
    
    # Relationships
    user = relationship("User")

class Achievement(Base):
    __tablename__ = "achievements"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    achievement_type = Column(String, nullable=False)  # streak, completion, score, etc.
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    icon_url = Column(String, nullable=True)
    points = Column(Integer, default=0)
    earned_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User")

class VideoProgress(Base):
    __tablename__ = "video_progress"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    video_id = Column(String, nullable=False)  # Video identifier (YouTube ID, URL, etc.)
    course_id = Column(String, ForeignKey("courses.id"), nullable=True)
    lesson_id = Column(String, ForeignKey("lessons.id"), nullable=True)
    watched_percentage = Column(Float, default=0.0)
    total_duration = Column(Float, default=0.0)  # Total video duration in seconds
    current_time = Column(Float, default=0.0)  # Current playback position in seconds
    is_completed = Column(Boolean, default=False)
    last_watched_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True), nullable=True)
    watch_count = Column(Integer, default=1)  # Number of times video was watched
    
    # Relationships
    user = relationship("User")
    course = relationship("Course")
    lesson = relationship("Lesson")

class UserActivity(Base):
    __tablename__ = "user_activities"
    
    id = Column(String, primary_key=True, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    activity_type = Column(String, nullable=False)  # video_watch, quiz_take, lesson_complete, course_enroll, etc.
    activity_data = Column(JSON, nullable=True)  # Additional activity metadata
    course_id = Column(String, ForeignKey("courses.id"), nullable=True)
    lesson_id = Column(String, ForeignKey("lessons.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User")
    course = relationship("Course")
    lesson = relationship("Lesson")



















