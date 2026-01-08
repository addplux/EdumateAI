"""
Student Analytics Service - Analyzes student pace and performance
Provides personalized learning recommendations
"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from collections import defaultdict
import statistics

logger = logging.getLogger(__name__)

class StudentAnalyticsService:
    """
    Analyzes student learning patterns and provides personalized recommendations.
    Tracks pace, performance, strengths, and weaknesses.
    """
    
    def __init__(self):
        # In-memory storage for demo (should use database in production)
        self.student_data = defaultdict(lambda: {
            'sessions': [],
            'questions': [],
            'code_reviews': [],
            'challenges': [],
            'topics_studied': defaultdict(int),
            'topic_performance': defaultdict(list),
            'learning_pace': [],
            'difficulty_progress': [],
        })
    
    def track_session(
        self,
        user_id: str,
        session_data: Dict[str, Any]
    ):
        """
        Track a learning session.
        
        Args:
            user_id: Student identifier
            session_data: Session information (duration, topic, completion, etc.)
        """
        try:
            session = {
                'timestamp': datetime.now().isoformat(),
                'duration_minutes': session_data.get('duration_minutes', 0),
                'topic': session_data.get('topic'),
                'completed': session_data.get('completed', False),
                'difficulty': session_data.get('difficulty', 'beginner'),
                'score': session_data.get('score'),
                'questions_asked': session_data.get('questions_asked', 0),
            }
            
            self.student_data[user_id]['sessions'].append(session)
            
            # Update topic tracking
            if session['topic']:
                self.student_data[user_id]['topics_studied'][session['topic']] += 1
            
            # Track learning pace
            self.student_data[user_id]['learning_pace'].append({
                'date': datetime.now().isoformat(),
                'sessions_count': len(self.student_data[user_id]['sessions']),
                'avg_duration': self._calculate_avg_session_duration(user_id)
            })
            
            logger.info(f"Tracked session for student {user_id}: {session['topic']}")
            
        except Exception as e:
            logger.error(f"Error tracking session: {e}")
    
    def track_quiz_result(
        self,
        user_id: str,
        quiz_data: Dict[str, Any]
    ):
        """
        Track a quiz result.
        
        Args:
            user_id: Student identifier
            quiz_data: Quiz details (topic, score, mistakes, etc.)
        """
        try:
            quiz = {
                'timestamp': datetime.now().isoformat(),
                'topic': quiz_data.get('topic'),
                'score': quiz_data.get('score', 0),
                'total_questions': quiz_data.get('total_questions', 0),
                'mistakes': quiz_data.get('mistakes', []),  # List of {question_text, user_answer, correct_answer}
                'hints_used': quiz_data.get('hints_used', 0),
                'time_spent_seconds': quiz_data.get('time_spent_seconds', 0),
            }
            
            # Initialize quizzes list if not exists (handling legacy data structure)
            if 'quizzes' not in self.student_data[user_id]:
                self.student_data[user_id]['quizzes'] = []
                
            self.student_data[user_id]['quizzes'].append(quiz)
            
            # Update topic tracking
            if quiz['topic']:
                self.student_data[user_id]['topics_studied'][quiz['topic']] += 1
                
                # Update performance with quiz score
                score_normalized = quiz['score'] / 100.0 if quiz['score'] > 1 else quiz['score']
                self.student_data[user_id]['topic_performance'][quiz['topic']].append(score_normalized)
            
            logger.info(f"Tracked quiz for student {user_id}: {quiz['topic']}")
            
        except Exception as e:
            logger.error(f"Error tracking quiz: {e}")

    def track_question(
        self,
        user_id: str,
        question_data: Dict[str, Any]
    ):
        """
        Track a question asked by the student.
        
        Args:
            user_id: Student identifier
            question_data: Question details (topic, difficulty, understanding, etc.)
        """
        try:
            question = {
                'timestamp': datetime.now().isoformat(),
                'question': question_data.get('question'),
                'topic': question_data.get('topic'),
                'difficulty': question_data.get('difficulty', 'beginner'),
                'understood': question_data.get('understood'),  # Student feedback
                'follow_up_questions': question_data.get('follow_up_count', 0),
                'hints_used': question_data.get('hints_used', 0),
            }
            
            self.student_data[user_id]['questions'].append(question)
            
            # Track topic performance
            topic = question.get('topic')
            if topic and question.get('understood') is not None:
                score = 1.0 if question['understood'] else 0.0
                self.student_data[user_id]['topic_performance'][topic].append(score)
            
            logger.info(f"Tracked question for student {user_id}")
            
        except Exception as e:
            logger.error(f"Error tracking question: {e}")
    
    def track_challenge(
        self,
        user_id: str,
        challenge_data: Dict[str, Any]
    ):
        """
        Track coding challenge attempt.
        
        Args:
            user_id: Student identifier
            challenge_data: Challenge details (topic, success, time taken, etc.)
        """
        try:
            challenge = {
                'timestamp': datetime.now().isoformat(),
                'topic': challenge_data.get('topic'),
                'difficulty': challenge_data.get('difficulty', 'beginner'),
                'completed': challenge_data.get('completed', False),
                'time_taken_minutes': challenge_data.get('time_taken_minutes'),
                'attempts': challenge_data.get('attempts', 1),
                'score': challenge_data.get('score'),  # 0-100
                'hints_used': challenge_data.get('hints_used', 0),
            }
            
            self.student_data[user_id]['challenges'].append(challenge)
            
            # Track difficulty progression
            if challenge.get('completed'):
                self.student_data[user_id]['difficulty_progress'].append({
                    'date': datetime.now().isoformat(),
                    'difficulty': challenge['difficulty'],
                    'success': True
                })
            
            logger.info(f"Tracked challenge for student {user_id}")
            
        except Exception as e:
            logger.error(f"Error tracking challenge: {e}")

    def get_mistakes_text(self, user_id: str) -> List[str]:
        """
        Get text of questions where student made mistakes.
        Used for BERT semantic similarity matching.
        """
        mistakes_text = []
        data = self.student_data[user_id]
        
        # Collect from quizzes
        if 'quizzes' in data:
            for quiz in data['quizzes']:
                for mistake in quiz.get('mistakes', []):
                    if isinstance(mistake, dict) and 'question_text' in mistake:
                        mistakes_text.append(mistake['question_text'])
                    elif isinstance(mistake, str):
                        mistakes_text.append(mistake)
                        
        # Collect from failed challenges
        for challenge in data['challenges']:
            if not challenge.get('completed', False):
                topic = challenge.get('topic', '')
                difficulty = challenge.get('difficulty', '')
                mistakes_text.append(f"Failed {difficulty} challenge in {topic}")
                
        return mistakes_text[-10:]  # Return most recent 10 mistakes
    
    def analyze_student_performance(
        self,
        user_id: str
    ) -> Dict[str, Any]:
        """
        Comprehensive analysis of student performance.
        
        Args:
            user_id: Student identifier
            
        Returns:
            Analysis report with strengths, weaknesses, and recommendations
        """
        try:
            data = self.student_data[user_id]
            
            if not data['sessions']:
                return {
                    'status': 'insufficient_data',
                    'message': 'Not enough learning data yet. Keep learning!'
                }
            
            analysis = {
                'overall_stats': self._get_overall_stats(user_id),
                'learning_pace': self._analyze_learning_pace(user_id),
                'topic_mastery': self._analyze_topic_mastery(user_id),
                'strengths': self._identify_strengths(user_id),
                'weaknesses': self._identify_weaknesses(user_id),
                'current_level': self._determine_current_level(user_id),
                'recommendations': self._generate_recommendations(user_id),
                'next_topics': self._suggest_next_topics(user_id),
            }
            
            return analysis
            
        except Exception as e:
            logger.error(f"Error analyzing student performance: {e}")
            return {'error': str(e)}
    
    def _get_overall_stats(self, user_id: str) -> Dict[str, Any]:
        """Get overall learning statistics"""
        data = self.student_data[user_id]
        
        total_sessions = len(data['sessions'])
        completed_sessions = sum(1 for s in data['sessions'] if s.get('completed'))
        total_questions = len(data['questions'])
        total_challenges = len(data['challenges'])
        completed_challenges = sum(1 for c in data['challenges'] if c.get('completed'))
        
        return {
            'total_sessions': total_sessions,
            'completed_sessions': completed_sessions,
            'completion_rate': completed_sessions / total_sessions if total_sessions > 0 else 0,
            'total_questions': total_questions,
            'total_challenges': total_challenges,
            'challenge_success_rate': completed_challenges / total_challenges if total_challenges > 0 else 0,
            'total_learning_time_minutes': sum(s.get('duration_minutes', 0) for s in data['sessions']),
        }
    
    def _analyze_learning_pace(self, user_id: str) -> Dict[str, Any]:
        """Analyze how fast the student is learning"""
        data = self.student_data[user_id]
        
        if len(data['sessions']) < 2:
            return {'pace': 'just_starting', 'description': 'Just getting started!'}
        
        # Calculate sessions per week
        first_session = datetime.fromisoformat(data['sessions'][0]['timestamp'])
        last_session = datetime.fromisoformat(data['sessions'][-1]['timestamp'])
        weeks = max((last_session - first_session).days / 7, 0.1)
        sessions_per_week = len(data['sessions']) / weeks
        
        # Calculate average session duration
        avg_duration = self._calculate_avg_session_duration(user_id)
        
        # Determine pace
        if sessions_per_week >= 5:
            pace = 'fast'
            description = '🚀 Fast learner - Great momentum!'
        elif sessions_per_week >= 3:
            pace = 'steady'
            description = '⚡ Steady pace - Consistent progress!'
        elif sessions_per_week >= 1:
            pace = 'moderate'
            description = '📈 Moderate pace - Keep it up!'
        else:
            pace = 'slow'
            description = '🐌 Could use more practice - Try more sessions!'
        
        return {
            'pace': pace,
            'description': description,
            'sessions_per_week': round(sessions_per_week, 1),
            'avg_session_duration_minutes': round(avg_duration, 1),
            'consistency_score': self._calculate_consistency_score(user_id),
        }
    
    def _analyze_topic_mastery(self, user_id: str) -> Dict[str, Any]:
        """Analyze mastery level for each topic"""
        data = self.student_data[user_id]
        
        topic_mastery = {}
        
        for topic, scores in data['topic_performance'].items():
            if scores:
                avg_score = statistics.mean(scores)
                total_attempts = len(scores)
                recent_scores = scores[-5:] if len(scores) > 5 else scores
                recent_avg = statistics.mean(recent_scores)
                
                # Determine mastery level
                if recent_avg >= 0.8:
                    level = 'mastered'
                    emoji = '✅'
                elif recent_avg >= 0.6:
                    level = 'proficient'
                    emoji = '📈'
                elif recent_avg >= 0.4:
                    level = 'learning'
                    emoji = '📚'
                else:
                    level = 'needs_practice'
                    emoji = '⚠️'
                
                topic_mastery[topic] = {
                    'level': level,
                    'emoji': emoji,
                    'avg_score': round(avg_score, 2),
                    'recent_avg': round(recent_avg, 2),
                    'total_attempts': total_attempts,
                    'improvement': round(recent_avg - avg_score, 2) if total_attempts > 5 else 0,
                }
        
        return topic_mastery
    
    def _identify_strengths(self, user_id: str) -> List[Dict[str, Any]]:
        """Identify student's strengths"""
        data = self.student_data[user_id]
        strengths = []
        
        # Analyze topic performance
        for topic, scores in data['topic_performance'].items():
            if scores and len(scores) >= 3:
                avg_score = statistics.mean(scores)
                if avg_score >= 0.7:
                    strengths.append({
                        'type': 'topic',
                        'name': topic,
                        'score': round(avg_score, 2),
                        'description': f'Strong understanding of {topic}'
                    })
        
        # Analyze challenge completion
        if data['challenges']:
            success_rate = sum(1 for c in data['challenges'] if c.get('completed')) / len(data['challenges'])
            if success_rate >= 0.7:
                strengths.append({
                    'type': 'problem_solving',
                    'name': 'Problem Solving',
                    'score': round(success_rate, 2),
                    'description': 'Excellent at completing coding challenges'
                })
        
        # Analyze consistency
        consistency = self._calculate_consistency_score(user_id)
        if consistency >= 0.7:
            strengths.append({
                'type': 'consistency',
                'name': 'Consistency',
                'score': consistency,
                'description': 'Very consistent learning habits'
            })
        
        return sorted(strengths, key=lambda x: x['score'], reverse=True)[:5]
    
    def _identify_weaknesses(self, user_id: str) -> List[Dict[str, Any]]:
        """Identify areas that need improvement"""
        data = self.student_data[user_id]
        weaknesses = []
        
        # Analyze topic performance
        for topic, scores in data['topic_performance'].items():
            if scores and len(scores) >= 3:
                avg_score = statistics.mean(scores)
                recent_scores = scores[-5:] if len(scores) > 5 else scores
                recent_avg = statistics.mean(recent_scores)
                
                if recent_avg < 0.5:
                    weaknesses.append({
                        'type': 'topic',
                        'name': topic,
                        'score': round(recent_avg, 2),
                        'description': f'Needs more practice with {topic}',
                        'recommendation': f'Review {topic} fundamentals and try more examples'
                    })
        
        # Analyze challenge completion
        if data['challenges'] and len(data['challenges']) >= 3:
            recent_challenges = data['challenges'][-5:]
            success_rate = sum(1 for c in recent_challenges if c.get('completed')) / len(recent_challenges)
            if success_rate < 0.5:
                weaknesses.append({
                    'type': 'problem_solving',
                    'name': 'Challenge Completion',
                    'score': round(success_rate, 2),
                    'description': 'Struggling with coding challenges',
                    'recommendation': 'Try easier challenges first and build confidence'
                })
        
        # Analyze consistency
        consistency = self._calculate_consistency_score(user_id)
        if consistency < 0.4:
            weaknesses.append({
                'type': 'consistency',
                'name': 'Study Consistency',
                'score': consistency,
                'description': 'Irregular learning schedule',
                'recommendation': 'Try to study regularly, even for short sessions'
            })
        
        return sorted(weaknesses, key=lambda x: x['score'])[:5]
    
    def _determine_current_level(self, user_id: str) -> Dict[str, Any]:
        """Determine student's current skill level"""
        data = self.student_data[user_id]
        
        # Analyze difficulty progression
        if data['difficulty_progress']:
            recent_difficulties = [d['difficulty'] for d in data['difficulty_progress'][-10:]]
            difficulty_map = {'beginner': 1, 'intermediate': 2, 'advanced': 3}
            avg_difficulty = statistics.mean([difficulty_map.get(d, 1) for d in recent_difficulties])
            
            if avg_difficulty >= 2.5:
                level = 'advanced'
                description = '🏆 Advanced - Ready for complex challenges!'
            elif avg_difficulty >= 1.5:
                level = 'intermediate'
                description = '📈 Intermediate - Making great progress!'
            else:
                level = 'beginner'
                description = '🌱 Beginner - Building strong foundations!'
        else:
            level = 'beginner'
            description = '🌱 Beginner - Just starting your journey!'
        
        return {
            'level': level,
            'description': description,
            'ready_for_next_level': self._check_level_advancement_readiness(user_id),
        }
    
    def _generate_recommendations(self, user_id: str) -> List[Dict[str, Any]]:
        """Generate personalized learning recommendations"""
        recommendations = []
        
        # Analyze weaknesses and suggest improvements
        weaknesses = self._identify_weaknesses(user_id)
        for weakness in weaknesses[:3]:
            if weakness['recommendation']:
                recommendations.append({
                    'priority': 'high',
                    'type': 'improvement',
                    'title': f"Work on {weakness['name']}",
                    'description': weakness['recommendation'],
                    'reason': weakness['description']
                })
        
        # Suggest next difficulty level if ready
        current_level = self._determine_current_level(user_id)
        if current_level['ready_for_next_level']:
            next_level_map = {
                'beginner': 'intermediate',
                'intermediate': 'advanced',
                'advanced': 'advanced'
            }
            next_level = next_level_map.get(current_level['level'])
            if next_level != current_level['level']:
                recommendations.append({
                    'priority': 'medium',
                    'type': 'advancement',
                    'title': f'Ready for {next_level.title()} Level!',
                    'description': f"You're doing great! Try {next_level} challenges.",
                    'reason': 'Consistent performance at current level'
                })
        
        # Suggest consistency improvement
        pace = self._analyze_learning_pace(user_id)
        if pace['consistency_score'] < 0.5:
            recommendations.append({
                'priority': 'medium',
                'type': 'habit',
                'title': 'Build Regular Study Habits',
                'description': 'Try to study at the same time each day, even for 15 minutes.',
                'reason': 'Consistency leads to better retention'
            })
        
        return recommendations
    
    def _suggest_next_topics(self, user_id: str) -> List[Dict[str, Any]]:
        """Suggest what topics to study next"""
        data = self.student_data[user_id]
        suggestions = []
        
        # Topics to suggest based on Python/React curriculum
        python_topics = [
            ('python_basics', 'Python Basics', ['variables', 'data types', 'operators']),
            ('control_flow', 'Control Flow', ['if/else', 'loops', 'iterations']),
            ('functions', 'Functions', ['def', 'parameters', 'return values']),
            ('data_structures', 'Data Structures', ['lists', 'dictionaries', 'tuples']),
            ('oop', 'Object-Oriented Programming', ['classes', 'objects', 'inheritance']),
            ('fastapi', 'FastAPI Framework', ['routes', 'endpoints', 'async']),
        ]
        
        react_topics = [
            ('react_basics', 'React Basics', ['JSX', 'components', 'props']),
            ('react_hooks', 'React Hooks', ['useState', 'useEffect', 'custom hooks']),
            ('state_management', 'State Management', ['Context', 'Redux', 'Zustand']),
            ('react_router', 'React Router', ['navigation', 'routes', 'params']),
            ('api_integration', 'API Integration', ['fetch', 'axios', 'async data']),
        ]
        
        all_topics = python_topics + react_topics
        
        # Find topics not yet mastered
        for topic_id, topic_name, subtopics in all_topics:
            if topic_id not in data['topic_performance'] or \
               statistics.mean(data['topic_performance'][topic_id]) < 0.7:
                suggestions.append({
                    'topic_id': topic_id,
                    'name': topic_name,
                    'subtopics': subtopics,
                    'reason': 'Not yet studied' if topic_id not in data['topic_performance'] else 'Needs more practice',
                    'recommended_duration_minutes': 30
                })
        
        return suggestions[:5]
    
    def _calculate_avg_session_duration(self, user_id: str) -> float:
        """Calculate average session duration"""
        data = self.student_data[user_id]
        durations = [s.get('duration_minutes', 0) for s in data['sessions'] if s.get('duration_minutes')]
        return statistics.mean(durations) if durations else 0
    
    def _calculate_consistency_score(self, user_id: str) -> float:
        """Calculate how consistent the student's learning schedule is"""
        data = self.student_data[user_id]
        
        if len(data['sessions']) < 3:
            return 0.5  # Neutral score for new students
        
        # Calculate gaps between sessions
        timestamps = [datetime.fromisoformat(s['timestamp']) for s in data['sessions']]
        timestamps.sort()
        
        gaps = [(timestamps[i+1] - timestamps[i]).days for i in range(len(timestamps)-1)]
        
        if not gaps:
            return 0.5
        
        # Ideal gap is 1-2 days
        ideal_gap = 1.5
        gap_scores = [max(0, 1 - abs(gap - ideal_gap) / 7) for gap in gaps]
        
        return statistics.mean(gap_scores)
    
    def _check_level_advancement_readiness(self, user_id: str) -> bool:
        """Check if student is ready to advance to next level"""
        data = self.student_data[user_id]
        
        if len(data['challenges']) < 5:
            return False
        
        # Check recent performance
        recent_challenges = data['challenges'][-10:]
        success_rate = sum(1 for c in recent_challenges if c.get('completed')) / len(recent_challenges)
        
        # Check topic mastery
        topic_mastery = self._analyze_topic_mastery(user_id)
        mastered_count = sum(1 for t in topic_mastery.values() if t['level'] in ['mastered', 'proficient'])
        total_topics = len(topic_mastery)
        
        mastery_rate = mastered_count / total_topics if total_topics > 0 else 0
        
        # Ready if success rate > 75% and mastery > 70%
        return success_rate >= 0.75 and mastery_rate >= 0.7

    def _get_video_insights(self, user_id: str) -> Dict[str, Any]:
        """Get video watching insights for a student"""
        try:
            # Import video progress service
            from app.services.video_progress_service import video_progress_service
            
            # Get video insights
            video_insights = video_progress_service.get_student_video_insights(user_id)
            
            if "error" in video_insights:
                return {
                    "total_videos_watched": 0,
                    "completed_videos": 0,
                    "video_completion_rate": 0,
                    "total_watch_time": 0,
                    "courses_engaged": 0
                }
            
            return {
                "total_videos_watched": video_insights.get("total_videos_watched", 0),
                "completed_videos": video_insights.get("completed_videos", 0),
                "video_completion_rate": video_insights.get("completion_rate", 0),
                "total_watch_time": video_insights.get("total_watch_time", 0),
                "courses_engaged": video_insights.get("courses_engaged", 0),
                "most_watched_course": video_insights.get("most_watched_course")
            }
        except Exception as e:
            logger.error(f"Error getting video insights: {e}")
            return {
                "total_videos_watched": 0,
                "completed_videos": 0,
                "video_completion_rate": 0,
                "total_watch_time": 0,
                "courses_engaged": 0
            }

# Create singleton instance
student_analytics_service = StudentAnalyticsService()

