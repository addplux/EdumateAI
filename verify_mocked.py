import sys
import os
import logging
from unittest.mock import MagicMock, patch
from typing import Dict, List, Any

# Setup logging
logging.basicConfig(level=logging.ERROR) # Only errors
logger = logging.getLogger(__name__)

# Mock modules that might be missing or cause issues
sys.modules['app.core.config'] = MagicMock()
sys.modules['app.services.ai_service'] = MagicMock()
sys.modules['app.services.bert_similarity_service'] = MagicMock()

with patch.dict(sys.modules, {
    'app.core.config': MagicMock(),
    'app.services.bert_similarity_service': MagicMock(),
    'app.services.student_analytics_service': MagicMock(),
    'numpy': MagicMock(),
    'sklearn.metrics.pairwise': MagicMock(),
    'sentence_transformers': MagicMock(),
    'torch': MagicMock(),
}):
    pass

def run_test():
    # Mock BERT Service
    mock_bert = MagicMock()
    mock_bert.is_loaded = True
    def mock_mistake_sim(mistake_texts, course_keywords):
        if "list" in course_keywords.lower() or "dictionar" in course_keywords.lower():
            return 0.8
        return 0.1
    mock_bert.calculate_mistake_similarity.side_effect = mock_mistake_sim
    
    sys.modules['app.services.bert_similarity_service'] = MagicMock()
    sys.modules['app.services.bert_similarity_service'].bert_similarity_service = mock_bert
    sys.modules['app.services.bert_similarity_service'].BERT_AVAILABLE = True
    
    sys.path.append(os.path.join(os.getcwd(), 'backend'))
    
    try:
        from app.services.recommendation_service import recommendation_service
        import app.services.recommendation_service as rs_module
        rs_module.bert_similarity_service = mock_bert
        rs_module.BERT_AVAILABLE = True
        
        # 1. Mock User Data
        user_id = "test_user_123"
        user_profile = {
            "preferred_categories": ["Programming"],
            "difficulty_level": "beginner",
            "interests": ["Python", "Web Development"],
            "topics_studied": ["Variables"]
        }
        
        # 2. Mock Performance Data
        user_performance = {
            "current_level": "beginner",
            "completion_rate": 0.5,
            "total_sessions": 5,
            "total_learning_time_minutes": 120,
            "quizzes": [
                {
                    "topic": "Python Basics",
                    "score": 60,
                    "hints_used": 2,
                    "mistakes": [
                        {"question_text": "Failed to understand list comprehension syntax"},
                        "Confused about dictionary keys"
                    ]
                }
            ],
            "challenges": [
                {
                    "topic": "Loops",
                    "completed": False,
                    "hints_used": 3
                }
            ],
            "topic_mastery": {
                "Python Basics": {"level": "needs_practice", "avg_score": 0.6}
            }
        }
        
        # 3. Mock Available Courses
        courses = [
            {
                "id": "c1",
                "title": "Advanced Python Lists",
                "description": "Master list comprehensions and advanced list operations.",
                "category": "Programming",
                "difficulty_level": "intermediate",
                "tags": ["lists", "comprehensions", "python"]
            },
            {
                "id": "c2",
                "title": "Python Dictionaries",
                "description": "Learn all about dictionaries and key-value pairs.",
                "category": "Programming",
                "difficulty_level": "beginner",
                "tags": ["dictionaries", "keys", "python"]
            },
            {
                "id": "c3",
                "title": "React Basics",
                "description": "Introduction to React and Components.",
                "category": "Programming",
                "difficulty_level": "beginner",
                "tags": ["react", "frontend"]
            }
        ]
        
        result = recommendation_service.get_hybrid_recommendations(
            user_id, user_profile, user_performance, courses
        )
        
        # 4. Verify
        metrics = result['algorithm_details']['metrics']
        hints_ok = metrics['hints_used'] == 5
        mistakes_ok = metrics['mistakes_found'] > 0
        
        c1_boosted = False
        c2_boosted = False
        c3_normal = False
        
        for rec in result['recommendations']:
            if rec['course_id'] == 'c1' and rec['mistake_similarity_score'] >= 0.8:
                c1_boosted = True
            if rec['course_id'] == 'c2' and rec['mistake_similarity_score'] >= 0.8:
                c2_boosted = True
            if rec['course_id'] == 'c3' and rec['mistake_similarity_score'] <= 0.1:
                c3_normal = True
                
        if hints_ok and mistakes_ok and c1_boosted and c2_boosted and c3_normal:
            print("VERIFICATION PASSED: All checks succeeded.")
        else:
            print("VERIFICATION FAILED:")
            print(f"Hints OK: {hints_ok} ({metrics['hints_used']})")
            print(f"Mistakes OK: {mistakes_ok}")
            print(f"C1 Boosted: {c1_boosted}")
            print(f"C2 Boosted: {c2_boosted}")
            print(f"C3 Normal: {c3_normal}")

    except Exception as e:
        print(f"Runtime Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_test()
