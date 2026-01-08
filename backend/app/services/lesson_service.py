"""
Lesson Service - Manages course lessons and content
"""

import json
import os
from typing import Dict, List, Optional, Any

class LessonService:
    """Service for managing course lessons"""
    
    def __init__(self):
        self.lessons_path = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), 
            'data', 
            'course_lessons.json'
        )
        self.lessons_data = self._load_lessons()
    
    def _load_lessons(self) -> Dict[str, Any]:
        """Load lessons from JSON file"""
        try:
            if os.path.exists(self.lessons_path):
                with open(self.lessons_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {"courses": {}}
        except Exception as e:
            print(f"Error loading lessons: {e}")
            return {"courses": {}}
    
    def get_course_lessons(self, course_id: str) -> List[Dict[str, Any]]:
        """Get all lessons for a specific course"""
        course_lessons = self.lessons_data.get("courses", {}).get(course_id, {})
        return course_lessons.get("lessons", [])
    
    def get_lesson(self, course_id: str, lesson_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific lesson"""
        lessons = self.get_course_lessons(course_id)
        for lesson in lessons:
            if lesson.get("id") == lesson_id:
                return lesson
        return None
    
    def get_lesson_count(self, course_id: str) -> int:
        """Get the number of lessons for a course"""
        lessons = self.get_course_lessons(course_id)
        return len(lessons)
    
    def get_course_duration(self, course_id: str) -> str:
        """Calculate total course duration from lessons"""
        lessons = self.get_course_lessons(course_id)
        total_minutes = 0
        
        for lesson in lessons:
            duration_str = lesson.get("duration", "0 minutes")
            # Extract minutes from duration string
            if "minutes" in duration_str:
                minutes = int(duration_str.split()[0])
                total_minutes += minutes
            elif "hours" in duration_str:
                hours = int(duration_str.split()[0])
                total_minutes += hours * 60
        
        hours = total_minutes // 60
        minutes = total_minutes % 60
        
        if hours > 0:
            return f"{hours} hours {minutes} minutes"
        else:
            return f"{minutes} minutes"
    
    def get_lesson_types(self, course_id: str) -> Dict[str, int]:
        """Get breakdown of lesson types (video, project, etc.)"""
        lessons = self.get_course_lessons(course_id)
        types = {}
        
        for lesson in lessons:
            lesson_type = lesson.get("type", "video")
            types[lesson_type] = types.get(lesson_type, 0) + 1
        
        return types
    
    def search_lessons(self, course_id: str, query: str) -> List[Dict[str, Any]]:
        """Search lessons by title or description"""
        lessons = self.get_course_lessons(course_id)
        query_lower = query.lower()
        
        matching_lessons = []
        for lesson in lessons:
            title = lesson.get("title", "").lower()
            description = lesson.get("description", "").lower()
            
            if query_lower in title or query_lower in description:
                matching_lessons.append(lesson)
        
        return matching_lessons
    
    def get_next_lesson(self, course_id: str, current_lesson_id: str) -> Optional[Dict[str, Any]]:
        """Get the next lesson in sequence"""
        lessons = self.get_course_lessons(course_id)
        
        for i, lesson in enumerate(lessons):
            if lesson.get("id") == current_lesson_id and i + 1 < len(lessons):
                return lessons[i + 1]
        
        return None
    
    def get_previous_lesson(self, course_id: str, current_lesson_id: str) -> Optional[Dict[str, Any]]:
        """Get the previous lesson in sequence"""
        lessons = self.get_course_lessons(course_id)
        
        for i, lesson in enumerate(lessons):
            if lesson.get("id") == current_lesson_id and i > 0:
                return lessons[i - 1]
        
        return None

# Create global instance
lesson_service = LessonService()
