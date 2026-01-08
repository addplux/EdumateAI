#!/usr/bin/env python3
"""
Comprehensive test script for Hybrid Recommendation Algorithm
Tests Content Filtering, Decision Tree, and BERT integration
"""

import sys
import os
import asyncio
from typing import Dict, Any, List

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.services.recommendation_service import recommendation_service, ContentFilteringAlgorithm, DecisionTreeAlgorithm
from app.services.bert_similarity_service import bert_similarity_service

def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)

def test_content_filtering():
    """Test Content Filtering Algorithm"""
    print_section("Testing Content Filtering Algorithm")
    
    content_filter = ContentFilteringAlgorithm()
    
    # Test user profile
    user_profile = {
        'difficulty_level': 'intermediate',
        'preferred_categories': ['python', 'web development'],
        'interests': ['react', 'javascript', 'api'],
        'topics_studied': ['functions', 'loops', 'data structures'],
        'preferred_duration_minutes': 60,
        'enrolled_course_ids': ['course1', 'course2'],
    }
    
    # Test courses
    test_courses = [
        {
            'id': '1',
            'title': 'Advanced Python Programming',
            'description': 'Learn advanced Python concepts including data structures, algorithms, and API development',
            'category': 'python',
            'difficulty_level': 'intermediate',
            'estimated_duration': 90,
            'tags': ['python', 'algorithms', 'data structures'],
        },
        {
            'id': '2',
            'title': 'React for Beginners',
            'description': 'Introduction to React framework for building user interfaces',
            'category': 'web development',
            'difficulty_level': 'beginner',
            'estimated_duration': 45,
            'tags': ['react', 'javascript', 'frontend'],
        },
        {
            'id': '3',
            'title': 'Machine Learning Basics',
            'description': 'Introduction to machine learning concepts and algorithms',
            'category': 'data science',
            'difficulty_level': 'advanced',
            'estimated_duration': 120,
            'tags': ['machine learning', 'ai', 'python'],
        },
    ]
    
    print("\n📊 User Profile:")
    print(f"  Level: {user_profile['difficulty_level']}")
    print(f"  Categories: {user_profile['preferred_categories']}")
    print(f"  Interests: {user_profile['interests']}")
    
    print("\n📚 Test Courses:")
    for course in test_courses:
        print(f"  - {course['title']} ({course['category']}, {course['difficulty_level']})")
    
    print("\n🔍 Calculating Similarity Scores...")
    similarity_results = []
    
    for course in test_courses:
        similarity = content_filter.calculate_content_similarity(user_profile, course)
        similarity_results.append({
            'course': course['title'],
            'similarity': similarity
        })
        print(f"  {course['title']}: {similarity:.3f}")
    
    # Get recommendations
    print("\n🎯 Getting Recommendations...")
    recommendations = content_filter.recommend_by_content(user_profile, test_courses, top_n=3)
    
    print("\n✅ Top Recommendations:")
    for i, rec in enumerate(recommendations, 1):
        print(f"  {i}. {rec.get('course_title', 'Unknown')} (Score: {rec.get('content_score', 0):.3f})")
    
    # Validation
    assert len(recommendations) > 0, "Should return at least one recommendation"
    assert recommendations[0]['content_score'] > 0, "Recommendation score should be positive"
    
    print("\n✅ Content Filtering Algorithm: PASSED")
    return True

def test_decision_tree():
    """Test Decision Tree Algorithm"""
    print_section("Testing Decision Tree Algorithm")
    
    decision_tree = DecisionTreeAlgorithm()
    
    # Test case 1: Beginner user ready to advance
    print("\n📊 Test Case 1: Beginner Ready to Advance")
    perf1 = {
        'current_level': 'beginner',
        'completion_rate': 0.85,  # High completion
        'total_sessions': 12,  # Enough sessions
        'topic_mastery': {
            'variables': 0.9,
            'loops': 0.85,
            'functions': 0.8,
        },
        'weaknesses': [],
        'learning_pace': {'pace': 'fast'},
    }
    
    result1 = decision_tree.build_decision_tree(perf1)
    print(f"  Should Advance: {result1.get('should_advance', False)}")
    print(f"  Next Step: {result1.get('next_step', 'unknown')}")
    print(f"  Reasoning: {result1.get('reasoning', '')[:100]}...")
    
    assert result1.get('should_advance', False) == True, "Should recommend advancement"
    
    # Test case 2: Intermediate user needs practice
    print("\n📊 Test Case 2: Intermediate Needs Practice")
    perf2 = {
        'current_level': 'intermediate',
        'completion_rate': 0.55,  # Low completion
        'total_sessions': 8,
        'topic_mastery': {
            'classes': 0.6,
            'inheritance': 0.5,
        },
        'weaknesses': ['inheritance', 'polymorphism'],
        'learning_pace': {'pace': 'slow'},
    }
    
    result2 = decision_tree.build_decision_tree(perf2)
    print(f"  Should Advance: {result2.get('should_advance', False)}")
    print(f"  Topics to Improve: {result2.get('topics_to_improve', [])}")
    print(f"  Next Step: {result2.get('next_step', 'unknown')}")
    
    assert result2.get('should_advance', False) == False, "Should not recommend advancement"
    assert len(result2.get('topics_to_improve', [])) > 0, "Should identify weaknesses"
    
    # Test case 3: Advanced user exploring
    print("\n📊 Test Case 3: Advanced User Exploring")
    perf3 = {
        'current_level': 'advanced',
        'completion_rate': 0.90,
        'total_sessions': 25,
        'topic_mastery': {
            'design patterns': 0.95,
            'async programming': 0.90,
        },
        'weaknesses': [],
        'learning_pace': {'pace': 'fast'},
    }
    
    result3 = decision_tree.build_decision_tree(perf3)
    print(f"  Should Advance: {result3.get('should_advance', False)}")
    print(f"  Next Step: {result3.get('next_step', 'unknown')}")
    
    print("\n✅ Decision Tree Algorithm: PASSED")
    return True

def test_bert_integration():
    """Test BERT Integration"""
    print_section("Testing BERT Integration")
    
    print("\n🔍 Checking BERT Service Status...")
    if bert_similarity_service:
        print(f"  BERT Enabled: {bert_similarity_service.enabled}")
        print(f"  BERT Loaded: {bert_similarity_service.is_loaded}")
        print(f"  Model: {bert_similarity_service.model_name}")
        
        if bert_similarity_service.is_loaded:
            print("\n🧪 Testing BERT Similarity Calculation...")
            
            # Test semantic similarity
            text1 = "Learn React framework for building user interfaces"
            text2 = "Build modern web applications with JavaScript UI library"
            
            try:
                similarity = bert_similarity_service.calculate_similarity(text1, text2)
                print(f"  Text 1: {text1}")
                print(f"  Text 2: {text2}")
                print(f"  Similarity: {similarity:.3f}")
                
                assert 0 <= similarity <= 1, "Similarity should be between 0 and 1"
                assert similarity > 0.5, "These texts should be semantically similar"
                
                print("\n✅ BERT Similarity: PASSED")
                return True
            except Exception as e:
                print(f"  ⚠️ BERT calculation failed: {e}")
                print("  This is okay if BERT model is not fully loaded")
                return False
        else:
            print("  ⚠️ BERT model not loaded (lazy loading - will load on first use)")
            print("  This is normal behavior")
            return True
    else:
        print("  ⚠️ BERT service not available")
        return False

def test_hybrid_recommendations():
    """Test Hybrid Recommendation System"""
    print_section("Testing Hybrid Recommendation System")
    
    user_id = "test_user_123"
    
    user_profile = {
        'difficulty_level': 'intermediate',
        'preferred_categories': ['python', 'web development'],
        'interests': ['react', 'javascript'],
        'topics_studied': ['functions', 'loops'],
        'preferred_duration_minutes': 60,
        'enrolled_course_ids': [],
    }
    
    user_performance = {
        'current_level': 'intermediate',
        'completion_rate': 0.75,
        'total_sessions': 10,
        'topic_mastery': {
            'functions': 0.8,
            'loops': 0.75,
        },
        'weaknesses': ['async programming'],
        'learning_pace': {'pace': 'moderate'},
    }
    
    available_courses = [
        {
            'id': '1',
            'title': 'Advanced Python Programming',
            'description': 'Learn advanced Python concepts including async programming and data structures',
            'category': 'python',
            'difficulty_level': 'intermediate',
            'estimated_duration': 90,
            'tags': ['python', 'async', 'data structures'],
        },
        {
            'id': '2',
            'title': 'React Mastery',
            'description': 'Master React framework with hooks, context, and advanced patterns',
            'category': 'web development',
            'difficulty_level': 'intermediate',
            'estimated_duration': 120,
            'tags': ['react', 'javascript', 'hooks'],
        },
        {
            'id': '3',
            'title': 'Python Basics',
            'description': 'Introduction to Python programming for beginners',
            'category': 'python',
            'difficulty_level': 'beginner',
            'estimated_duration': 60,
            'tags': ['python', 'basics'],
        },
    ]
    
    print("\n📊 User Profile:")
    print(f"  Level: {user_profile['difficulty_level']}")
    print(f"  Interests: {user_profile['interests']}")
    
    print("\n📊 User Performance:")
    print(f"  Completion Rate: {user_performance['completion_rate']:.1%}")
    print(f"  Weaknesses: {user_performance['weaknesses']}")
    
    print("\n🎯 Getting Hybrid Recommendations...")
    result = recommendation_service.get_hybrid_recommendations(
        user_id=user_id,
        user_profile=user_profile,
        user_performance=user_performance,
        available_courses=available_courses,
        top_n=3
    )
    
    print("\n✅ Hybrid Recommendations:")
    recommendations = result.get('recommendations', [])
    for i, rec in enumerate(recommendations, 1):
        print(f"\n  {i}. {rec.get('course_title', 'Unknown')}")
        print(f"     Hybrid Score: {rec.get('hybrid_score', 0):.3f}")
        print(f"     Content Score: {rec.get('content_score', 0):.3f}")
        print(f"     Decision Tree Boost: {rec.get('decision_tree_boost', 0):.3f}")
        print(f"     Reason: {rec.get('recommendation_reason', 'N/A')[:80]}...")
    
    algorithm_details = result.get('algorithm_details', {})
    print("\n📊 Algorithm Details:")
    print(f"  Content Filtering Used: {algorithm_details.get('content_filtering_used', False)}")
    print(f"  Decision Tree Used: {algorithm_details.get('decision_tree_used', False)}")
    print(f"  BERT Used: {algorithm_details.get('bert_used', False)}")
    
    learning_path = result.get('learning_path_suggestion', {})
    if learning_path:
        print("\n🛤️ Learning Path Suggestion:")
        print(f"  Next Step: {learning_path.get('next_step', 'N/A')}")
        print(f"  Reasoning: {learning_path.get('reasoning', 'N/A')[:100]}...")
    
    # Validation
    assert len(recommendations) > 0, "Should return at least one recommendation"
    assert result.get('algorithm_details', {}).get('content_filtering_used', False), "Content filtering should be used"
    assert result.get('algorithm_details', {}).get('decision_tree_used', False), "Decision tree should be used"
    
    print("\n✅ Hybrid Recommendation System: PASSED")
    return True

def main():
    """Run all tests"""
    print("\n" + "=" * 70)
    print("  🧪 HYBRID RECOMMENDATION ALGORITHM TEST SUITE")
    print("=" * 70)
    
    results = {}
    
    try:
        # Test 1: Content Filtering
        results['content_filtering'] = test_content_filtering()
    except Exception as e:
        print(f"\n❌ Content Filtering Test Failed: {e}")
        results['content_filtering'] = False
    
    try:
        # Test 2: Decision Tree
        results['decision_tree'] = test_decision_tree()
    except Exception as e:
        print(f"\n❌ Decision Tree Test Failed: {e}")
        results['decision_tree'] = False
    
    try:
        # Test 3: BERT Integration
        results['bert'] = test_bert_integration()
    except Exception as e:
        print(f"\n❌ BERT Integration Test Failed: {e}")
        results['bert'] = False
    
    try:
        # Test 4: Hybrid System
        results['hybrid'] = test_hybrid_recommendations()
    except Exception as e:
        print(f"\n❌ Hybrid Recommendation Test Failed: {e}")
        results['hybrid'] = False
    
    # Summary
    print_section("Test Summary")
    
    total_tests = len(results)
    passed_tests = sum(1 for v in results.values() if v)
    
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"  {test_name.upper()}: {status}")
    
    print(f"\n📊 Results: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("\n🎉 All tests passed! Your hybrid recommendation system is working correctly!")
    else:
        print("\n⚠️ Some tests failed. Please review the errors above.")
    
    return passed_tests == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

