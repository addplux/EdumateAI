import sys
import os
import logging

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from app.services.recommendation_service import recommendation_service
from app.services.student_analytics_service import student_analytics_service

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_exact_flow():
    print("\n--- Testing Exact Hybrid Recommendation Flow ---")
    
    # 1. Mock User Data
    user_id = "test_user_123"
    user_profile = {
        "preferred_categories": ["Programming"],
        "difficulty_level": "beginner",
        "interests": ["Python", "Web Development"],
        "topics_studied": ["Variables"]
    }
    
    # 2. Mock Performance Data with Quizzes and Mistakes
    # This simulates the "Collect Past Submissions" and "Collect Quiz Results" steps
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
                    "Failed to understand list comprehension syntax",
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
    
    # 4. Run Recommendation
    print("Generating recommendations...")
    result = recommendation_service.get_hybrid_recommendations(
        user_id, user_profile, user_performance, courses
    )
    
    # 5. Verify Results
    print("\n--- Algorithm Details ---")
    for step in result['algorithm_details']['process_flow']:
        print(step)
        
    print(f"\nHints Used: {result['algorithm_details']['metrics']['hints_used']}")
    print(f"Mistakes Found: {result['algorithm_details']['metrics']['mistakes_found']}")
    
    print("\n--- Top Recommendations ---")
    for rec in result['recommendations']:
        print(f"\nCourse: {rec['course_title']}")
        print(f"Hybrid Score: {rec['hybrid_score']}")
        print(f"  - Content Score: {rec['content_score']}")
        print(f"  - Tree Score: {rec['decision_tree_score']}")
        print(f"  - Mistake/BERT Score: {rec['mistake_similarity_score']}")
        print(f"Reason: {rec['recommendation_reason']}")
        
    # Check if "Advanced Python Lists" or "Python Dictionaries" got boosted due to mistakes
    # The user made mistakes in "list comprehension" and "dictionary keys"
    # So c1 and c2 should have high BERT scores
    
    c1_rec = next((r for r in result['recommendations'] if r['course_id'] == 'c1'), None)
    if c1_rec and c1_rec['mistake_similarity_score'] > 0:
        print("\n✅ SUCCESS: Mistake embeddings successfully boosted relevant course!")
    else:
        print("\n⚠️ WARNING: Mistake embeddings might not be working or BERT is disabled.")

if __name__ == "__main__":
    test_exact_flow()
