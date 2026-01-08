from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from app.core.database import get_db
from app.models.course import Course, Lesson, QuizQuestion
from app.models.progress import Enrollment, LessonProgress, UserAnswer
from app.api.v1.endpoints.auth import get_current_user
from app.schemas.course import CourseResponse, LessonResponse, QuizQuestionResponse
from app.services.ai_service import ai_service
from app.services.supabase_service import supabase_service
from typing import List, Optional, Dict, Any
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

@router.get("/courses", response_model=List[CourseResponse])
async def get_courses(
    category: Optional[str] = Query(None, description="Filter by category"),
    difficulty: Optional[str] = Query(None, description="Filter by difficulty level"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get available courses with filtering and search"""
    # If database is not available, try Supabase or return empty list
    if db is None:
        try:
            # Try to get courses from Supabase
            courses_data = await supabase_service.get_courses(limit=limit, offset=offset)
            # Convert Supabase data to CourseResponse format
            # For now, return empty list if Supabase doesn't have courses
            return []
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"Error getting courses from Supabase: {e}")
            return []
    
    try:
        query = db.query(Course).filter(Course.is_published == True)
        
        if category:
            query = query.filter(Course.category == category)
        
        if difficulty:
            query = query.filter(Course.difficulty_level == difficulty)
        
        if search:
            query = query.filter(
                Course.title.ilike(f"%{search}%") | 
                Course.description.ilike(f"%{search}%")
            )
        
        courses = query.order_by(desc(Course.created_at)).offset(offset).limit(limit).all()
        return courses
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error getting courses: {e}")
        return []

@router.get("/courses/{course_id}", response_model=CourseResponse)
async def get_course(
    course_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific course by ID"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    return course

@router.post("/courses/{course_id}/enroll")
async def enroll_in_course(
    course_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Enroll in a course"""
    user_id = current_user["user_id"]
    
    # Check if course exists
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Course not found"
        )
    
    # Check if already enrolled
    existing_enrollment = db.query(Enrollment).filter(
        and_(Enrollment.user_id == user_id, Enrollment.course_id == course_id)
    ).first()
    
    if existing_enrollment:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Already enrolled in this course"
        )
    
    # Create enrollment
    enrollment = Enrollment(
        user_id=user_id,
        course_id=course_id,
        enrolled_at=datetime.utcnow()
    )
    
    db.add(enrollment)
    db.commit()
    db.refresh(enrollment)
    
    return {"message": "Successfully enrolled in course", "enrollment_id": enrollment.id}

@router.get("/courses/{course_id}/lessons", response_model=List[LessonResponse])
async def get_course_lessons(
    course_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get lessons for a specific course"""
    # Check if user is enrolled
    user_id = current_user["user_id"]
    enrollment = db.query(Enrollment).filter(
        and_(Enrollment.user_id == user_id, Enrollment.course_id == course_id)
    ).first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enrolled in this course"
        )
    
    lessons = db.query(Lesson).filter(
        Lesson.course_id == course_id,
        Lesson.is_published == True
    ).order_by(Lesson.order_index).all()
    
    return lessons

@router.get("/lessons/{lesson_id}", response_model=LessonResponse)
async def get_lesson(
    lesson_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific lesson"""
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    # Check if user is enrolled in the course
    user_id = current_user["user_id"]
    enrollment = db.query(Enrollment).filter(
        and_(Enrollment.user_id == user_id, Enrollment.course_id == lesson.course_id)
    ).first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enrolled in this course"
        )
    
    return lesson

@router.post("/lessons/{lesson_id}/start")
async def start_lesson(
    lesson_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Start a lesson session"""
    user_id = current_user["user_id"]
    
    # Get lesson and check enrollment
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    enrollment = db.query(Enrollment).filter(
        and_(Enrollment.user_id == user_id, Enrollment.course_id == lesson.course_id)
    ).first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enrolled in this course"
        )
    
    # Check if lesson progress already exists
    existing_progress = db.query(LessonProgress).filter(
        and_(LessonProgress.user_id == user_id, LessonProgress.lesson_id == lesson_id)
    ).first()
    
    if existing_progress:
        # Update existing progress
        existing_progress.started_at = datetime.utcnow()
        existing_progress.is_completed = False
    else:
        # Create new progress
        lesson_progress = LessonProgress(
            user_id=user_id,
            lesson_id=lesson_id,
            enrollment_id=enrollment.id,
            started_at=datetime.utcnow()
        )
        db.add(lesson_progress)
    
    db.commit()
    
    return {"message": "Lesson started successfully"}

@router.post("/lessons/{lesson_id}/complete")
async def complete_lesson(
    lesson_id: str,
    time_spent: int = Query(..., description="Time spent in seconds"),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Mark a lesson as completed"""
    user_id = current_user["user_id"]
    
    # Get lesson progress
    progress = db.query(LessonProgress).filter(
        and_(LessonProgress.user_id == user_id, LessonProgress.lesson_id == lesson_id)
    ).first()
    
    if not progress:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson progress not found"
        )
    
    # Update progress
    progress.is_completed = True
    progress.completed_at = datetime.utcnow()
    progress.time_spent = time_spent
    progress.progress_percentage = 100.0
    
    # Update enrollment progress
    enrollment = db.query(Enrollment).filter(Enrollment.id == progress.enrollment_id).first()
    if enrollment:
        # Calculate course progress
        total_lessons = db.query(func.count(Lesson.id)).filter(
            Lesson.course_id == enrollment.course_id,
            Lesson.is_published == True
        ).scalar() or 0
        
        completed_lessons = db.query(func.count(LessonProgress.id)).filter(
            and_(
                LessonProgress.enrollment_id == enrollment.id,
                LessonProgress.is_completed == True
            )
        ).scalar() or 0
        
        enrollment.progress_percentage = (completed_lessons / total_lessons * 100) if total_lessons > 0 else 0
        
        # Check if course is completed
        if enrollment.progress_percentage >= 100:
            enrollment.is_completed = True
            enrollment.completed_at = datetime.utcnow()
    
    db.commit()
    
    return {"message": "Lesson completed successfully"}

@router.get("/lessons/{lesson_id}/quiz", response_model=List[QuizQuestionResponse])
async def get_lesson_quiz(
    lesson_id: str,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get quiz questions for a lesson"""
    # Check if user has access to the lesson
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    user_id = current_user["user_id"]
    enrollment = db.query(Enrollment).filter(
        and_(Enrollment.user_id == user_id, Enrollment.course_id == lesson.course_id)
    ).first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enrolled in this course"
        )
    
    questions = db.query(QuizQuestion).filter(
        QuizQuestion.lesson_id == lesson_id
    ).order_by(QuizQuestion.order_index).all()
    
    return questions

@router.post("/lessons/{lesson_id}/quiz/submit")
async def submit_quiz_answers(
    lesson_id: str,
    answers: Dict[str, Any],
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit quiz answers"""
    user_id = current_user["user_id"]
    
    # Get lesson and check access
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lesson not found"
        )
    
    enrollment = db.query(Enrollment).filter(
        and_(Enrollment.user_id == user_id, Enrollment.course_id == lesson.course_id)
    ).first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enrolled in this course"
        )
    
    # Get quiz questions
    questions = db.query(QuizQuestion).filter(QuizQuestion.lesson_id == lesson_id).all()
    
    total_points = 0
    earned_points = 0
    correct_answers = 0
    
    # Process each answer
    for question in questions:
        total_points += question.points
        user_answer = answers.get(question.id)
        
        if user_answer is not None:
            is_correct = user_answer == question.correct_answer
            points_earned = question.points if is_correct else 0
            
            if is_correct:
                correct_answers += 1
                earned_points += points_earned
            
            # Save user answer
            user_answer_record = UserAnswer(
                user_id=user_id,
                question_id=question.id,
                answer=user_answer,
                is_correct=is_correct,
                points_earned=points_earned
            )
            db.add(user_answer_record)
    
    db.commit()
    
    score_percentage = (earned_points / total_points * 100) if total_points > 0 else 0
    
    return {
        "score_percentage": score_percentage,
        "correct_answers": correct_answers,
        "total_questions": len(questions),
        "earned_points": earned_points,
        "total_points": total_points
    }

@router.post("/courses/generate-content")
async def generate_course_content(
    topic: str,
    difficulty: str = "beginner",
    content_type: str = "explanation",
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate AI-powered course content"""
    try:
        content = await ai_service.generate_lesson_content(topic, difficulty, content_type)
        return content
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate content: {str(e)}"
        )

@router.post("/courses/generate-quiz")
async def generate_quiz_questions(
    topic: str,
    difficulty: str = "beginner",
    num_questions: int = 5,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Generate AI-powered quiz questions"""
    try:
        questions = await ai_service.generate_quiz_questions(topic, difficulty, num_questions)
        return {"questions": questions}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate quiz: {str(e)}"
        )



















