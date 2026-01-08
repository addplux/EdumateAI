"""
Hybrid Recommendation Service
Combines Content Filtering and Decision Tree algorithms
for personalized course and learning path recommendations
Enhanced with BERT semantic similarity
"""

import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import math

# Try to import BERT similarity service
try:
    from app.services.bert_similarity_service import bert_similarity_service
    BERT_AVAILABLE = True
except Exception:
    BERT_AVAILABLE = False
    bert_similarity_service = None

logger = logging.getLogger(__name__)


class ContentFilteringAlgorithm:
    """
    Content-Based Filtering Algorithm
    Recommends courses based on similarity to user's preferences and past behavior
    """
    
    def __init__(self):
        self.feature_weights = {
            'category': 0.3,
            'difficulty_level': 0.25,
            'tags': 0.2,
            'description': 0.15,
            'estimated_duration': 0.1,
        }
    
    def calculate_content_similarity(
        self,
        user_profile: Dict[str, Any],
        course: Dict[str, Any]
    ) -> float:
        """
        Calculate similarity score between user profile and course content
        
        Args:
            user_profile: User preferences and history
            course: Course features
            
        Returns:
            Similarity score (0-1)
        """
        try:
            similarity_scores = []
            
            # 1. Category similarity
            user_categories = user_profile.get('preferred_categories', [])
            course_category = course.get('category', '').lower()
            category_match = 1.0 if course_category in [c.lower() for c in user_categories] else 0.0
            similarity_scores.append(('category', category_match))
            
            # 2. Difficulty level similarity
            user_level = user_profile.get('difficulty_level', 'beginner').lower()
            course_level = course.get('difficulty_level', 'beginner').lower()
            difficulty_map = {'beginner': 1, 'intermediate': 2, 'advanced': 3}
            user_level_num = difficulty_map.get(user_level, 1)
            course_level_num = difficulty_map.get(course_level, 1)
            # Prefer same level or one level above
            if course_level_num == user_level_num:
                difficulty_match = 1.0
            elif course_level_num == user_level_num + 1:
                difficulty_match = 0.8  # Slightly harder is good
            elif course_level_num == user_level_num - 1:
                difficulty_match = 0.6  # Easier is acceptable
            else:
                difficulty_match = 0.3  # Too far apart
            similarity_scores.append(('difficulty_level', difficulty_match))
            
            # 3. Tags/keywords similarity
            user_interests = user_profile.get('interests', [])
            user_topics = user_profile.get('topics_studied', [])
            course_tags = course.get('tags', []) or []
            course_description = course.get('description', '').lower()
            
            # Check for matching keywords
            all_user_keywords = [i.lower() for i in user_interests] + [t.lower() for t in user_topics]
            matching_keywords = 0
            for keyword in all_user_keywords:
                if keyword in course_description or any(keyword in tag.lower() for tag in course_tags):
                    matching_keywords += 1
            
            # Normalize tag similarity
            max_keywords = max(len(all_user_keywords), 1)
            tag_match = min(matching_keywords / max_keywords, 1.0)
            similarity_scores.append(('tags', tag_match))
            
            # 4. Description similarity (BERT semantic similarity if available, else TF-IDF-like)
            user_studied_content = ' '.join(user_topics + user_interests).lower()
            course_desc = course_description
            
            if BERT_AVAILABLE and bert_similarity_service and bert_similarity_service.is_loaded:
                # Use BERT for semantic similarity
                try:
                    # Combine user interests and topics
                    user_profile_text = f"{' '.join(user_interests)} {' '.join(user_topics)}"
                    
                    # Calculate BERT semantic similarity
                    bert_similarity = bert_similarity_service.enhance_content_similarity(
                        user_profile_text=user_profile_text,
                        course_description=course_desc,
                        course_tags=course_tags
                    )
                    desc_match = bert_similarity
                except Exception as e:
                    logger.warning(f"BERT similarity failed, using keyword matching: {e}")
                    # Fallback to keyword matching
                    common_words = set(user_studied_content.split()) & set(course_desc.split())
                    if len(course_desc.split()) > 0:
                        desc_match = len(common_words) / len(set(course_desc.split()))
                    else:
                        desc_match = 0.0
            else:
                # Fallback to keyword matching (TF-IDF-like approach)
                common_words = set(user_studied_content.split()) & set(course_desc.split())
                if len(course_desc.split()) > 0:
                    desc_match = len(common_words) / len(set(course_desc.split()))
                else:
                    desc_match = 0.0
            
            similarity_scores.append(('description', desc_match))
            
            # 5. Duration preference
            user_preferred_duration = user_profile.get('preferred_duration_minutes', 60)
            course_duration = course.get('estimated_duration', 60)
            duration_diff = abs(user_preferred_duration - course_duration)
            # Prefer courses within 30 minutes of preferred duration
            duration_match = max(0, 1 - (duration_diff / 60))
            similarity_scores.append(('estimated_duration', duration_match))
            
            # Calculate weighted similarity
            total_similarity = sum(
                self.feature_weights.get(feature, 0) * score
                for feature, score in similarity_scores
            )
            
            return total_similarity
            
        except Exception as e:
            logger.error(f"Error calculating content similarity: {e}")
            return 0.0
    
    def recommend_by_content(
        self,
        user_profile: Dict[str, Any],
        courses: List[Dict[str, Any]],
        top_n: int = 10
    ) -> List[Tuple[Dict[str, Any], float]]:
        """
        Get content-based recommendations
        
        Args:
            user_profile: User preferences and history
            courses: List of available courses
            top_n: Number of top recommendations to return
            
        Returns:
            List of (course, similarity_score) tuples sorted by score
        """
        try:
            scored_courses = []
            
            for course in courses:
                similarity = self.calculate_content_similarity(user_profile, course)
                scored_courses.append((course, similarity))
            
            # Sort by similarity score (descending)
            scored_courses.sort(key=lambda x: x[1], reverse=True)
            
            return scored_courses[:top_n]
            
        except Exception as e:
            logger.error(f"Error in content-based recommendation: {e}")
            return []


class DecisionTreeAlgorithm:
    """
    Decision Tree Algorithm
    Makes learning path decisions based on user performance and learning patterns
    """
    
    def __init__(self):
        self.decision_rules = {
            'beginner': {
                'completion_rate_threshold': 0.7,
                'sessions_threshold': 5,
                'next_level': 'intermediate',
            },
            'intermediate': {
                'completion_rate_threshold': 0.75,
                'sessions_threshold': 10,
                'next_level': 'advanced',
            },
            'advanced': {
                'completion_rate_threshold': 0.8,
                'sessions_threshold': 15,
                'next_level': 'advanced',  # Stay at advanced
            },
        }
    
    def build_decision_tree(
        self,
        user_performance: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Build decision tree for learning path recommendation
        
        Args:
            user_performance: User's learning performance data
            
        Returns:
            Decision tree node with recommendations
        """
        try:
            # Root node: Check user level
            current_level = user_performance.get('current_level', 'beginner')
            completion_rate = user_performance.get('completion_rate', 0.0)
            total_sessions = user_performance.get('total_sessions', 0)
            topic_mastery = user_performance.get('topic_mastery', {})
            weaknesses = user_performance.get('weaknesses', [])
            
            # Decision node 1: Should user advance level?
            should_advance = self._should_advance_level(
                current_level, completion_rate, total_sessions, topic_mastery
            )
            
            # Decision node 2: What topics need improvement?
            topics_to_improve = self._identify_topics_to_improve(weaknesses, topic_mastery)
            
            # Decision node 3: What's the next learning step?
            next_step = self._determine_next_step(
                should_advance, topics_to_improve, current_level, user_performance
            )
            
            # Decision node 4: Recommended course type
            recommended_course_type = self._recommend_course_type(
                user_performance, topics_to_improve
            )
            
            return {
                'current_level': current_level,
                'should_advance': should_advance,
                'topics_to_improve': topics_to_improve,
                'next_step': next_step,
                'recommended_course_type': recommended_course_type,
                'confidence_score': self._calculate_confidence(user_performance),
                'reasoning': self._generate_reasoning(
                    should_advance, topics_to_improve, next_step
                ),
            }
            
        except Exception as e:
            logger.error(f"Error building decision tree: {e}")
            return {
                'current_level': 'beginner',
                'should_advance': False,
                'topics_to_improve': [],
                'next_step': 'continue_current_level',
                'recommended_course_type': 'practice',
                'confidence_score': 0.5,
                'reasoning': 'Insufficient data for decision',
            }
    
    def _should_advance_level(
        self,
        current_level: str,
        completion_rate: float,
        total_sessions: int,
        topic_mastery: Dict[str, Any]
    ) -> bool:
        """Decision: Should user advance to next difficulty level?"""
        rules = self.decision_rules.get(current_level, self.decision_rules['beginner'])
        
        # Check completion rate
        if completion_rate < rules['completion_rate_threshold']:
            return False
        
        # Check session count
        if total_sessions < rules['sessions_threshold']:
            return False
        
        # Check topic mastery
        if topic_mastery:
            mastered_count = sum(
                1 for t in topic_mastery.values()
                if isinstance(t, dict) and t.get('level') in ['mastered', 'proficient']
            )
            total_topics = len(topic_mastery)
            mastery_rate = mastered_count / total_topics if total_topics > 0 else 0
            
            if mastery_rate < 0.7:
                return False
        
        return True
    
    def _identify_topics_to_improve(
        self,
        weaknesses: List[Dict[str, Any]],
        topic_mastery: Dict[str, Any]
    ) -> List[str]:
        """Decision: What topics need improvement?"""
        topics = []
        
        # Add topics from weaknesses
        for weakness in weaknesses:
            if weakness.get('type') == 'topic':
                topics.append(weakness.get('name', ''))
        
        # Add topics with low mastery
        for topic, mastery_data in topic_mastery.items():
            if isinstance(mastery_data, dict):
                if mastery_data.get('level') in ['needs_practice', 'learning']:
                    if topic not in topics:
                        topics.append(topic)
        
        return topics[:5]  # Top 5 topics to improve
    
    def _determine_next_step(
        self,
        should_advance: bool,
        topics_to_improve: List[str],
        current_level: str,
        user_performance: Dict[str, Any]
    ) -> str:
        """Decision: What's the next learning step?"""
        if should_advance:
            return f'advance_to_{self.decision_rules.get(current_level, {}).get("next_level", "intermediate")}'
        
        if topics_to_improve:
            return 'practice_weak_topics'
        
        # Check learning pace
        pace = user_performance.get('learning_pace', {})
        if isinstance(pace, dict) and pace.get('pace') == 'fast':
            return 'explore_new_topics'
        
        return 'continue_current_level'
    
    def _recommend_course_type(
        self,
        user_performance: Dict[str, Any],
        topics_to_improve: List[str]
    ) -> str:
        """Decision: What type of course to recommend?"""
        if topics_to_improve:
            return 'practice'  # Practice courses for weak topics
        
        # Check recent activity
        recent_sessions = user_performance.get('recent_sessions', [])
        if len(recent_sessions) < 3:
            return 'introductory'  # Need more foundational courses
        
        completion_rate = user_performance.get('completion_rate', 0.0)
        if completion_rate > 0.8:
            return 'advanced'  # Ready for advanced content
        
        return 'intermediate'  # Standard intermediate courses
    
    def _calculate_confidence(self, user_performance: Dict[str, Any]) -> float:
        """Calculate confidence score for decision tree recommendations"""
        confidence = 0.5  # Base confidence
        
        # More data = higher confidence
        total_sessions = user_performance.get('total_sessions', 0)
        if total_sessions >= 20:
            confidence += 0.2
        elif total_sessions >= 10:
            confidence += 0.1
        
        # Consistent performance = higher confidence
        completion_rate = user_performance.get('completion_rate', 0.0)
        if completion_rate > 0.75:
            confidence += 0.2
        elif completion_rate > 0.5:
            confidence += 0.1
        
        # Topic mastery data = higher confidence
        topic_mastery = user_performance.get('topic_mastery', {})
        if len(topic_mastery) >= 5:
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def _generate_reasoning(
        self,
        should_advance: bool,
        topics_to_improve: List[str],
        next_step: str
    ) -> str:
        """Generate human-readable reasoning for decision"""
        reasons = []
        
        if should_advance:
            reasons.append("You've mastered the current level and are ready to advance.")
        
        if topics_to_improve:
            reasons.append(f"Focus on improving: {', '.join(topics_to_improve[:3])}.")
        
        if next_step == 'continue_current_level':
            reasons.append("Continue practicing at your current level to build stronger foundations.")
        elif next_step.startswith('advance_to_'):
            reasons.append("You're ready to tackle more challenging content!")
        elif next_step == 'practice_weak_topics':
            reasons.append("Practice your weaker topics to improve overall performance.")
        
        return ' '.join(reasons) if reasons else "Keep learning and building your skills!"


class HybridRecommendationService:
    """
    Hybrid Recommendation Service
    Combines Content Filtering and Decision Tree algorithms
    """
    
    def __init__(self):
        self.content_filtering = ContentFilteringAlgorithm()
        self.decision_tree = DecisionTreeAlgorithm()
        self.hybrid_weights = {
            'content_filtering': 0.6,  # 60% weight on content similarity
            'decision_tree': 0.4,      # 40% weight on learning path decisions
        }
    
    def get_hybrid_recommendations(
        self,
        user_id: str,
        user_profile: Dict[str, Any],
        user_performance: Dict[str, Any],
        available_courses: List[Dict[str, Any]],
        top_n: int = 10
    ) -> Dict[str, Any]:
        """
        Get hybrid recommendations following the exact process flow:
        1. Collect Past Submissions, Quiz Results, Time & Hints
        2. Calculate Mastery Scores
        3. Parallel: Content-Based + Decision Tree + BERT Semantic
        4. Apply Weights (60% Content + 40% Tree) + BERT refinement
        5. Generate Final Ranked List
        """
        try:
            # --- Step 1: Collect Data ---
            # (Data is passed in via user_performance, but we extract specific metrics)
            past_submissions = user_performance.get('challenges', [])
            quiz_results = user_performance.get('quizzes', [])
            time_spent = user_performance.get('total_learning_time_minutes', 0)
            hints_used = sum(s.get('hints_used', 0) for s in past_submissions) + \
                         sum(q.get('hints_used', 0) for q in quiz_results)
            
            # --- Step 2: Calculate Mastery Scores per Topic ---
            # (Mastery is pre-calculated in analytics, but we ensure it's used)
            topic_mastery = user_performance.get('topic_mastery', {})
            
            # --- Step 3: Fork / Parallel Processing ---
            
            # Branch A: Content-Based Filtering (TF-IDF + topic tags)
            content_recommendations = self.content_filtering.recommend_by_content(
                user_profile, available_courses, len(available_courses)
            )
            content_scores_map = {c['id']: score for c, score in content_recommendations}
            
            # Branch B: Decision-Tree Prediction (based on historical paths)
            decision_tree_result = self.decision_tree.build_decision_tree(user_performance)
            
            # Branch C: BERT Semantic Similarity (mistake embeddings vs topic keywords)
            mistake_scores_map = {}
            if BERT_AVAILABLE and bert_similarity_service and bert_similarity_service.is_loaded:
                # Get mistake texts from analytics service (simulated here as we don't have direct access to service instance)
                # In a real app, we'd call student_analytics_service.get_mistakes_text(user_id)
                mistakes_text = []
                for q in quiz_results:
                    for m in q.get('mistakes', []):
                        if isinstance(m, dict): mistakes_text.append(m.get('question_text', ''))
                        elif isinstance(m, str): mistakes_text.append(m)
                
                if mistakes_text:
                    for course in available_courses:
                        course_desc = course.get('description', '') + " " + " ".join(course.get('tags', []))
                        mistake_score = bert_similarity_service.calculate_mistake_similarity(
                            mistake_texts=mistakes_text,
                            course_keywords=course_desc
                        )
                        mistake_scores_map[course['id']] = mistake_score
            
            # --- Step 4: Apply Weights (60% Content + 40% Tree) + BERT refinement ---
            final_scores = []
            
            for course in available_courses:
                course_id = course['id']
                
                # 1. Content Score (Normalized 0-1)
                content_score = content_scores_map.get(course_id, 0.0)
                
                # 2. Decision Tree Score (Normalized 0-1)
                decision_score = self._calculate_decision_tree_score(
                    course, decision_tree_result, user_profile
                )
                
                # 3. BERT Refinement (Mistake Similarity)
                bert_refinement = mistake_scores_map.get(course_id, 0.0)
                
                # Formula: (0.6 * Content) + (0.4 * Tree) + BERT_Refinement
                # We cap BERT refinement impact to 0.2 to avoid skewing too much
                weighted_score = (
                    (self.hybrid_weights['content_filtering'] * content_score) + 
                    (self.hybrid_weights['decision_tree'] * decision_score) +
                    (bert_refinement * 0.2)
                )
                
                # Generate reason
                reason = self._generate_recommendation_reason(
                    course, content_score, decision_score, decision_tree_result
                )
                if bert_refinement > 0.5:
                    reason = "Recommended to help with recent mistakes. " + reason
                
                final_scores.append({
                    'course': course,
                    'hybrid_score': weighted_score,
                    'content_score': content_score,
                    'decision_tree_score': decision_score,
                    'bert_score': bert_refinement,
                    'reason': reason
                })
            
            # --- Step 5: Generate Final Ranked List ---
            final_scores.sort(key=lambda x: x['hybrid_score'], reverse=True)
            
            # --- Step 6: Return Top 3-5 Recommended Next Topics ---
            final_recommendations = final_scores[:top_n]
            
            return {
                'user_id': user_id,
                'recommendations': [
                    {
                        'course_id': rec['course'].get('id'),
                        'course_title': rec['course'].get('title'),
                        'course_description': rec['course'].get('description'),
                        'category': rec['course'].get('category'),
                        'difficulty_level': rec['course'].get('difficulty_level'),
                        'thumbnail_url': rec['course'].get('thumbnail_url'),
                        'estimated_duration': rec['course'].get('estimated_duration'),
                        'hybrid_score': round(rec['hybrid_score'], 4),
                        'content_score': round(rec['content_score'], 4),
                        'decision_tree_score': round(rec['decision_tree_score'], 4),
                        'mistake_similarity_score': round(rec['bert_score'], 4),
                        'recommendation_reason': rec['reason'],
                    }
                    for rec in final_recommendations
                ],
                'algorithm_details': {
                    'process_flow': [
                        "1. Collected Past Submissions & Quiz Results",
                        "2. Calculated Mastery Scores",
                        "3. Applied Hybrid Logic (Content + Tree + BERT)",
                        "4. Weighted Scores: 60% Content + 40% Tree + BERT Refinement",
                        "5. Generated Final Ranked List"
                    ],
                    'metrics': {
                        'hints_used': hints_used,
                        'quizzes_analyzed': len(quiz_results),
                        'mistakes_found': len(mistake_scores_map) if mistake_scores_map else 0
                    },
                    'decision_tree_result': decision_tree_result,
                },
                'learning_path_suggestion': {
                    'next_step': decision_tree_result.get('next_step'),
                    'recommended_course_type': decision_tree_result.get('recommended_course_type'),
                    'topics_to_focus': decision_tree_result.get('topics_to_improve', []),
                    'should_advance_level': decision_tree_result.get('should_advance'),
                    'reasoning': decision_tree_result.get('reasoning'),
                },
            }
            
        except Exception as e:
            logger.error(f"Error generating hybrid recommendations: {e}")
            return {
                'user_id': user_id,
                'recommendations': [],
                'algorithm_details': {
                    'error': str(e),
                },
                'learning_path_suggestion': {},
            }
    
    def _apply_decision_tree_filter(
        self,
        content_recommendations: List[Tuple[Dict[str, Any], float]],
        decision_tree_result: Dict[str, Any]
    ) -> List[Tuple[Dict[str, Any], float]]:
        """Filter content recommendations based on decision tree decisions"""
        filtered = []
        
        recommended_course_type = decision_tree_result.get('recommended_course_type', 'intermediate')
        topics_to_improve = decision_tree_result.get('topics_to_improve', [])
        should_advance = decision_tree_result.get('should_advance', False)
        current_level = decision_tree_result.get('current_level', 'beginner')
        
        for course, content_score in content_recommendations:
            course_level = course.get('difficulty_level', 'beginner').lower()
            course_category = course.get('category', '').lower()
            
            # Apply decision tree filters
            score_multiplier = 1.0
            
            # Filter by level advancement decision
            if should_advance:
                next_level = self.decision_tree.decision_rules.get(current_level, {}).get('next_level', 'intermediate')
                if course_level == next_level:
                    score_multiplier *= 1.2  # Boost courses at next level
                elif course_level == current_level:
                    score_multiplier *= 0.8  # Reduce current level courses
            else:
                if course_level == current_level:
                    score_multiplier *= 1.1  # Prefer current level
                elif course_level not in [current_level, self._get_next_level(current_level)]:
                    score_multiplier *= 0.7  # Reduce courses too far from current level
            
            # Filter by topics to improve
            if topics_to_improve:
                course_desc = course.get('description', '').lower()
                course_tags = [tag.lower() for tag in (course.get('tags', []) or [])]
                topic_match = any(
                    topic.lower() in course_desc or topic.lower() in course_tags
                    for topic in topics_to_improve
                )
                if topic_match:
                    score_multiplier *= 1.3  # Boost courses matching weak topics
            
            # Apply multiplier to score
            adjusted_score = content_score * score_multiplier
            filtered.append((course, adjusted_score))
        
        # Re-sort by adjusted score
        filtered.sort(key=lambda x: x[1], reverse=True)
        return filtered
    
    def _calculate_hybrid_scores(
        self,
        filtered_courses: List[Tuple[Dict[str, Any], float]],
        decision_tree_result: Dict[str, Any],
        user_profile: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Calculate final hybrid scores combining both algorithms"""
        recommendations = []
        
        decision_confidence = decision_tree_result.get('confidence_score', 0.5)
        next_step = decision_tree_result.get('next_step', 'continue_current_level')
        
        for course, content_score in filtered_courses:
            # Calculate decision tree score
            decision_score = self._calculate_decision_tree_score(
                course, decision_tree_result, user_profile
            )
            
            # Calculate hybrid score
            hybrid_score = (
                self.hybrid_weights['content_filtering'] * content_score +
                self.hybrid_weights['decision_tree'] * decision_score * decision_confidence
            )
            
            # Generate recommendation reason
            reason = self._generate_recommendation_reason(
                course, content_score, decision_score, decision_tree_result
            )
            
            recommendations.append({
                'course': course,
                'content_score': content_score,
                'decision_tree_score': decision_score,
                'hybrid_score': hybrid_score,
                'reason': reason,
            })
        
        return recommendations
    
    def _calculate_decision_tree_score(
        self,
        course: Dict[str, Any],
        decision_tree_result: Dict[str, Any],
        user_profile: Dict[str, Any]
    ) -> float:
        """Calculate how well course matches decision tree recommendations"""
        score = 0.5  # Base score
        
        recommended_type = decision_tree_result.get('recommended_course_type', 'intermediate')
        topics_to_improve = decision_tree_result.get('topics_to_improve', [])
        next_step = decision_tree_result.get('next_step', 'continue_current_level')
        
        # Match course type
        course_difficulty = course.get('difficulty_level', 'intermediate').lower()
        if recommended_type == 'practice' and course_difficulty == 'beginner':
            score += 0.2
        elif recommended_type == 'advanced' and course_difficulty == 'advanced':
            score += 0.2
        elif recommended_type == 'intermediate' and course_difficulty == 'intermediate':
            score += 0.2
        
        # Match topics to improve
        if topics_to_improve:
            course_desc = course.get('description', '').lower()
            course_tags = [tag.lower() for tag in (course.get('tags', []) or [])]
            matching_topics = sum(
                1 for topic in topics_to_improve
                if topic.lower() in course_desc or topic.lower() in course_tags
            )
            if matching_topics > 0:
                score += min(0.3, matching_topics * 0.1)
        
        # Match next step
        if next_step.startswith('advance_to_'):
            next_level = next_step.replace('advance_to_', '')
            if course_difficulty == next_level:
                score += 0.2
        
        return min(score, 1.0)
    
    def _generate_recommendation_reason(
        self,
        course: Dict[str, Any],
        content_score: float,
        decision_score: float,
        decision_tree_result: Dict[str, Any]
    ) -> str:
        """Generate human-readable reason for recommendation"""
        reasons = []
        
        if content_score > 0.7:
            reasons.append("Matches your interests and learning style")
        
        topics_to_improve = decision_tree_result.get('topics_to_improve', [])
        course_desc = course.get('description', '').lower()
        matching_topics = [
            topic for topic in topics_to_improve
            if topic.lower() in course_desc
        ]
        if matching_topics:
            reasons.append(f"Helps improve: {', '.join(matching_topics[:2])}")
        
        if decision_tree_result.get('should_advance'):
            reasons.append("Supports your advancement to the next level")
        
        return '. '.join(reasons) if reasons else "Recommended based on your learning progress"
    
    def _get_next_level(self, current_level: str) -> str:
        """Get next difficulty level"""
        level_map = {
            'beginner': 'intermediate',
            'intermediate': 'advanced',
            'advanced': 'advanced',
        }
        return level_map.get(current_level.lower(), 'intermediate')


# Create global instance
recommendation_service = HybridRecommendationService()

