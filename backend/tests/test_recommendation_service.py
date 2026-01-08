"""
Unit tests for Recommendation Service
Tests Content Filtering, Decision Tree, and Hybrid algorithms
"""

import pytest
import sys
import os

# Add the app directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

from app.services.recommendation_service import (
    ContentFilteringAlgorithm,
    DecisionTreeAlgorithm,
    recommendation_service
)


class TestContentFiltering:
    """Test Content Filtering Algorithm"""
    
    def test_calculate_similarity(self):
        """Test content similarity calculation"""
        algorithm = ContentFilteringAlgorithm()
        
        user_profile = {
            'difficulty_level': 'intermediate',
            'preferred_categories': ['python'],
            'interests': ['react'],
            'topics_studied': ['functions'],
            'preferred_duration_minutes': 60,
        }
        
        course = {
            'category': 'python',
            'difficulty_level': 'intermediate',
            'description': 'Learn Python and React',
            'estimated_duration': 60,
            'tags': ['python', 'react'],
        }
        
        similarity = algorithm.calculate_content_similarity(user_profile, course)
        
        assert 0 <= similarity <= 1, "Similarity should be between 0 and 1"
        assert similarity > 0.5, "Should have good similarity for matching profile"
    
    def test_recommend_by_content(self):
        """Test content-based recommendations"""
        algorithm = ContentFilteringAlgorithm()
        
        user_profile = {
            'difficulty_level': 'beginner',
            'preferred_categories': ['web development'],
            'interests': ['javascript'],
            'topics_studied': [],
            'preferred_duration_minutes': 60,
        }
        
        courses = [
            {
                'id': '1',
                'title': 'JavaScript Basics',
                'category': 'web development',
                'difficulty_level': 'beginner',
                'description': 'Learn JavaScript',
                'estimated_duration': 60,
                'tags': ['javascript'],
            },
            {
                'id': '2',
                'title': 'Advanced Python',
                'category': 'programming',
                'difficulty_level': 'advanced',
                'description': 'Advanced Python',
                'estimated_duration': 120,
                'tags': ['python'],
            },
        ]
        
        recommendations = algorithm.recommend_by_content(user_profile, courses, top_n=2)
        
        assert len(recommendations) > 0, "Should return recommendations"
        assert recommendations[0]['content_score'] > 0, "Should have positive score"


class TestDecisionTree:
    """Test Decision Tree Algorithm"""
    
    def test_build_decision_tree_advance(self):
        """Test decision tree for advancement"""
        algorithm = DecisionTreeAlgorithm()
        
        performance = {
            'current_level': 'beginner',
            'completion_rate': 0.85,
            'total_sessions': 12,
            'topic_mastery': {'variables': 0.9, 'loops': 0.85},
            'weaknesses': [],
            'learning_pace': {'pace': 'fast'},
        }
        
        result = algorithm.build_decision_tree(performance)
        
        assert 'should_advance' in result
        assert 'next_step' in result
        assert result['should_advance'] == True, "Should recommend advancement"
    
    def test_build_decision_tree_practice(self):
        """Test decision tree for practice needed"""
        algorithm = DecisionTreeAlgorithm()
        
        performance = {
            'current_level': 'intermediate',
            'completion_rate': 0.55,
            'total_sessions': 8,
            'topic_mastery': {'classes': 0.6},
            'weaknesses': ['inheritance'],
            'learning_pace': {'pace': 'slow'},
        }
        
        result = algorithm.build_decision_tree(performance)
        
        assert result['should_advance'] == False, "Should not recommend advancement"
        assert len(result.get('topics_to_improve', [])) > 0, "Should identify weaknesses"


class TestHybridRecommendations:
    """Test Hybrid Recommendation System"""
    
    def test_get_hybrid_recommendations(self):
        """Test hybrid recommendation system"""
        user_id = "test_user"
        
        user_profile = {
            'difficulty_level': 'intermediate',
            'preferred_categories': ['python'],
            'interests': ['react'],
            'topics_studied': ['functions'],
            'preferred_duration_minutes': 60,
            'enrolled_course_ids': [],
        }
        
        user_performance = {
            'current_level': 'intermediate',
            'completion_rate': 0.75,
            'total_sessions': 10,
            'topic_mastery': {'functions': 0.8},
            'weaknesses': [],
            'learning_pace': {'pace': 'moderate'},
        }
        
        available_courses = [
            {
                'id': '1',
                'title': 'Python Advanced',
                'description': 'Advanced Python programming',
                'category': 'python',
                'difficulty_level': 'intermediate',
                'estimated_duration': 90,
                'tags': ['python'],
            },
        ]
        
        result = recommendation_service.get_hybrid_recommendations(
            user_id=user_id,
            user_profile=user_profile,
            user_performance=user_performance,
            available_courses=available_courses,
            top_n=1
        )
        
        assert 'recommendations' in result
        assert 'algorithm_details' in result
        assert len(result['recommendations']) > 0, "Should return recommendations"
        assert result['algorithm_details']['content_filtering_used'] == True
        assert result['algorithm_details']['decision_tree_used'] == True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

