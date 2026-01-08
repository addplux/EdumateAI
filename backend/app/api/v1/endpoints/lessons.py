"""
Lessons API endpoints
"""

from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from app.services.lesson_service import lesson_service

router = APIRouter()

@router.get("/courses/{course_id}/lessons")
async def get_course_lessons(course_id: str) -> List[Dict[str, Any]]:
    """Get all lessons for a specific course"""
    try:
        lessons = lesson_service.get_course_lessons(course_id)
        if not lessons:
            raise HTTPException(status_code=404, detail="Course not found or has no lessons")
        return lessons
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/courses/{course_id}/lessons/{lesson_id}")
async def get_lesson(course_id: str, lesson_id: str) -> Dict[str, Any]:
    """Get a specific lesson"""
    try:
        lesson = lesson_service.get_lesson(course_id, lesson_id)
        if not lesson:
            raise HTTPException(status_code=404, detail="Lesson not found")
        return lesson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/courses/{course_id}/lesson-count")
async def get_lesson_count(course_id: str) -> Dict[str, int]:
    """Get the number of lessons for a course"""
    try:
        count = lesson_service.get_lesson_count(course_id)
        return {"lesson_count": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/courses/{course_id}/duration")
async def get_course_duration(course_id: str) -> Dict[str, str]:
    """Get calculated course duration from lessons"""
    try:
        duration = lesson_service.get_course_duration(course_id)
        return {"duration": duration}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/courses/{course_id}/lesson-types")
async def get_lesson_types(course_id: str) -> Dict[str, int]:
    """Get breakdown of lesson types"""
    try:
        types = lesson_service.get_lesson_types(course_id)
        return types
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/courses/{course_id}/lessons/search")
async def search_lessons(course_id: str, q: str) -> List[Dict[str, Any]]:
    """Search lessons by title or description"""
    try:
        lessons = lesson_service.search_lessons(course_id, q)
        return lessons
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/courses/{course_id}/lessons/{lesson_id}/next")
async def get_next_lesson(course_id: str, lesson_id: str) -> Dict[str, Any]:
    """Get the next lesson in sequence"""
    try:
        next_lesson = lesson_service.get_next_lesson(course_id, lesson_id)
        if not next_lesson:
            raise HTTPException(status_code=404, detail="No next lesson found")
        return next_lesson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/courses/{course_id}/lessons/{lesson_id}/previous")
async def get_previous_lesson(course_id: str, lesson_id: str) -> Dict[str, Any]:
    """Get the previous lesson in sequence"""
    try:
        prev_lesson = lesson_service.get_previous_lesson(course_id, lesson_id)
        if not prev_lesson:
            raise HTTPException(status_code=404, detail="No previous lesson found")
        return prev_lesson
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
