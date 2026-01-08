"""
Analytics Service - Tracks real learner performance data using database
"""

from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from collections import defaultdict
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from app.models.progress import StudySession, LessonProgress, Enrollment, Achievement
from app.models.tutor import ChatSession
import logging

logger = logging.getLogger(__name__)

class AnalyticsService:
    def __init__(self):
        # No file storage - all data comes from database
        pass

    def track_learning_session(self, user_id: str, course_id: str, lesson_id: str, 
                             duration_minutes: int, completion_percentage: float,
                             difficulty_level: str = "beginner", db: Optional[Session] = None):
        """
        Track a learning session in the database.
        Note: This method should be called with a database session from the API endpoint.
        """
        if db is None:
            logger.warning("track_learning_session called without database session - session not tracked")
            return {
            'timestamp': datetime.now().isoformat(),
            'course_id': course_id,
            'lesson_id': lesson_id,
            'duration_minutes': duration_minutes,
            'completion_percentage': completion_percentage,
            'difficulty_level': difficulty_level,
            'efficiency_score': self._calculate_efficiency_score(duration_minutes, completion_percentage)
        }
        
        try:
            import uuid
            session = StudySession(
                id=str(uuid.uuid4()),
                user_id=user_id,
                course_id=course_id,
                lesson_id=lesson_id,
                duration_minutes=duration_minutes,
                started_at=datetime.now(),
                ended_at=datetime.now(),
                session_type='study',
                notes={'completion_percentage': completion_percentage, 'difficulty_level': difficulty_level}
            )
            db.add(session)
            db.commit()
            db.refresh(session)
            
            return {
                'id': session.id,
                'timestamp': session.started_at.isoformat(),
                'course_id': course_id,
                'lesson_id': lesson_id,
                'duration_minutes': duration_minutes,
                'completion_percentage': completion_percentage,
                'difficulty_level': difficulty_level,
                'efficiency_score': self._calculate_efficiency_score(duration_minutes, completion_percentage)
            }
        except Exception as e:
            logger.error(f"Error tracking session in database: {e}")
            db.rollback()
            raise

    def _calculate_efficiency_score(self, duration_minutes: int, completion_percentage: float) -> float:
        """Calculate learning efficiency score"""
        if duration_minutes == 0:
            return 0.0
        
        # Efficiency = completion percentage per minute
        base_efficiency = completion_percentage / duration_minutes
        
        # Bonus for high completion rates
        if completion_percentage >= 90:
            base_efficiency *= 1.2
        elif completion_percentage >= 70:
            base_efficiency *= 1.1
        
        return min(100.0, base_efficiency * 10)  # Scale to 0-100

    def _calculate_performance_metrics_from_db(self, sessions_data: List[Dict]) -> Dict[str, Any]:
        """Calculate performance metrics from database sessions"""
        if not sessions_data:
            return {
                'total_study_time_hours': 0,
                'average_completion_rate': 0,
                'learning_efficiency': 0,
                'learning_speed_lessons_per_hour': 0,
                'consistency_score': 0,
                'total_sessions': 0,
                'recent_sessions_count': 0
            }
        
        recent_sessions = sessions_data[-30:]  # Last 30 sessions
        
        # Calculate metrics
        total_time = sum(s.get('duration_minutes', 0) for s in recent_sessions)
        avg_completion = sum(s.get('completion_percentage', 0) for s in recent_sessions) / len(recent_sessions) if recent_sessions else 0
        avg_efficiency = sum(s.get('efficiency_score', 0) for s in recent_sessions) / len(recent_sessions) if recent_sessions else 0
        
        # Learning speed (lessons per hour)
        learning_speed = len(recent_sessions) / (total_time / 60) if total_time > 0 else 0
        
        # Consistency score (based on regular learning)
        consistency_score = self._calculate_consistency_score(sessions_data)
        
        return {
            'total_study_time_hours': round(total_time / 60, 2),
            'average_completion_rate': round(avg_completion, 1),
            'learning_efficiency': round(avg_efficiency, 1),
            'learning_speed_lessons_per_hour': round(learning_speed, 2),
            'consistency_score': round(consistency_score, 1),
            'total_sessions': len(sessions_data),
            'recent_sessions_count': len(recent_sessions)
        }

    def _calculate_consistency_score(self, sessions: List[Dict]) -> float:
        """Calculate learning consistency score"""
        if len(sessions) < 2:
            return 0.0
        
        # Group sessions by date
        daily_sessions = defaultdict(int)
        for session in sessions:
            date = datetime.fromisoformat(session['timestamp']).date()
            daily_sessions[date] += 1
        
        # Calculate consistency based on regular learning days
        total_days = len(daily_sessions)
        if total_days == 0:
            return 0.0
        
        # Bonus for consecutive learning days
        dates = sorted(daily_sessions.keys())
        consecutive_days = 1
        max_consecutive = 1
        
        for i in range(1, len(dates)):
            if (dates[i] - dates[i-1]).days == 1:
                consecutive_days += 1
                max_consecutive = max(max_consecutive, consecutive_days)
            else:
                consecutive_days = 1
        
        # Consistency score based on regularity and streaks
        regularity_score = min(100, (total_days / 30) * 100)  # Days in last 30
        streak_bonus = min(50, max_consecutive * 5)  # Bonus for streaks
        
        return min(100, regularity_score + streak_bonus)

    def _calculate_learning_pace_from_db(self, sessions_data: List[Dict]) -> Dict[str, Any]:
        """Calculate learning pace analytics from database sessions"""
        if not sessions_data:
            return {
                'weekly_pace': {'sessions_count': 0, 'total_time_hours': 0, 'avg_session_duration': 0},
                'monthly_pace': {'sessions_count': 0, 'total_time_hours': 0, 'avg_session_duration': 0},
                'pace_trend': 'insufficient_data'
            }
        
        # Calculate pace over different time periods
        now = datetime.now()
        week_ago = now - timedelta(days=7)
        month_ago = now - timedelta(days=30)
        
        week_sessions = [s for s in sessions_data if datetime.fromisoformat(s['timestamp']) >= week_ago]
        month_sessions = [s for s in sessions_data if datetime.fromisoformat(s['timestamp']) >= month_ago]
        
        return {
            'weekly_pace': {
                'sessions_count': len(week_sessions),
                'total_time_hours': round(sum(s.get('duration_minutes', 0) for s in week_sessions) / 60, 2),
                'avg_session_duration': round(sum(s.get('duration_minutes', 0) for s in week_sessions) / len(week_sessions), 1) if week_sessions else 0
            },
            'monthly_pace': {
                'sessions_count': len(month_sessions),
                'total_time_hours': round(sum(s.get('duration_minutes', 0) for s in month_sessions) / 60, 2),
                'avg_session_duration': round(sum(s.get('duration_minutes', 0) for s in month_sessions) / len(month_sessions), 1) if month_sessions else 0
            },
            'pace_trend': self._calculate_pace_trend(sessions_data)
        }

    def _calculate_pace_trend(self, sessions: List[Dict]) -> str:
        """Calculate learning pace trend"""
        if len(sessions) < 4:
            return "insufficient_data"
        
        # Compare last 2 weeks vs previous 2 weeks
        now = datetime.now()
        two_weeks_ago = now - timedelta(days=14)
        four_weeks_ago = now - timedelta(days=28)
        
        recent_sessions = [s for s in sessions if datetime.fromisoformat(s['timestamp']) >= two_weeks_ago]
        previous_sessions = [s for s in sessions if 
                           two_weeks_ago > datetime.fromisoformat(s['timestamp']) >= four_weeks_ago]
        
        if not recent_sessions or not previous_sessions:
            return "insufficient_data"
        
        recent_pace = len(recent_sessions) / 14  # sessions per day
        previous_pace = len(previous_sessions) / 14
        
        if recent_pace > previous_pace * 1.1:
            return "accelerating"
        elif recent_pace < previous_pace * 0.9:
            return "slowing_down"
        else:
            return "steady"

    def _calculate_skill_progression_from_db(self, sessions_data: List[Dict], db: Session, user_id: str) -> Dict[str, Any]:
        """Calculate skill progression from database enrollments and sessions"""
        skill_progression = {}
        
        try:
            # Get enrollments to find courses user is enrolled in
            enrollments = db.query(Enrollment).filter(
                Enrollment.user_id == user_id
            ).all()
            
            for enrollment in enrollments:
                course_id = enrollment.course_id
                if not course_id:
                    continue
                
                # Get sessions for this course
                course_sessions = [s for s in sessions_data if s.get('course_id') == course_id]
                
                if course_sessions:
                    total_time = sum(s.get('duration_minutes', 0) for s in course_sessions)
                    completion_rates = [s.get('completion_percentage', 0) for s in course_sessions]
                    avg_completion = sum(completion_rates) / len(completion_rates) if completion_rates else 0
                    sessions_count = len(course_sessions)
                    
                    # Calculate skill level based on completion rate and sessions
                    if avg_completion >= 90 and sessions_count >= 5:
                        skill_level = 5  # Expert
                    elif avg_completion >= 80 and sessions_count >= 3:
                        skill_level = 4  # Advanced
                    elif avg_completion >= 70 and sessions_count >= 2:
                        skill_level = 3  # Intermediate
                    elif avg_completion >= 50:
                        skill_level = 2  # Beginner+
                    else:
                        skill_level = 1  # Novice
                    
                    skill_progression[course_id] = {
                        'total_time': round(total_time / 60, 2),  # Convert to hours
                        'completion_rate': round(avg_completion, 1),
                        'sessions_count': sessions_count,
                        'skill_level': skill_level
                    }
        except Exception as e:
            logger.error(f"Error calculating skill progression: {e}")
        
        return skill_progression

    def _calculate_time_analytics_from_db(self, sessions_data: List[Dict]) -> Dict[str, Any]:
        """Calculate time-based analytics from database sessions"""
        if not sessions_data:
            return {
                'peak_learning_hour': 0,
                'peak_learning_day': 'Monday',
                'hourly_distribution': {},
                'daily_distribution': {},
                'learning_streak_days': 0
            }
        
        # Analyze learning patterns by time of day
        hour_counts = defaultdict(int)
        day_counts = defaultdict(int)
        
        for session in sessions_data:
            try:
                timestamp = datetime.fromisoformat(session['timestamp'])
                hour_counts[timestamp.hour] += 1
                day_counts[timestamp.strftime('%A')] += 1
            except (ValueError, KeyError):
                continue
        
        # Find peak learning times
        peak_hour = max(hour_counts.items(), key=lambda x: x[1])[0] if hour_counts else 0
        peak_day = max(day_counts.items(), key=lambda x: x[1])[0] if day_counts else "Monday"
        
        return {
            'peak_learning_hour': peak_hour,
            'peak_learning_day': peak_day,
            'hourly_distribution': dict(hour_counts),
            'daily_distribution': dict(day_counts),
            'learning_streak_days': self._calculate_learning_streak(sessions_data)
        }

    def _calculate_learning_streak(self, sessions: List[Dict]) -> int:
        """Calculate current learning streak in days"""
        if not sessions:
            return 0
        
        # Sort sessions by date
        dates = sorted(set(datetime.fromisoformat(s['timestamp']).date() for s in sessions))
        
        if not dates:
            return 0
        
        # Calculate streak from most recent date
        streak = 1
        current_date = dates[-1]
        
        for i in range(len(dates) - 2, -1, -1):
            if (current_date - dates[i]).days == 1:
                streak += 1
                current_date = dates[i]
            else:
                break
        
        return streak

    def get_user_analytics(self, user_id: str, db: Optional[Session] = None) -> Dict[str, Any]:
        """
        Get comprehensive analytics for a user from database.
        Note: This method should be called with a database session from the API endpoint.
        """
        if db is None:
            logger.warning("get_user_analytics called without database session - returning default analytics")
            return self._get_default_analytics()
        
        try:
            # Get sessions from database
            sessions = db.query(StudySession).filter(
                StudySession.user_id == user_id
            ).order_by(desc(StudySession.started_at)).limit(100).all()
            
            # Convert to dict format for compatibility
            sessions_data = []
            for session in sessions:
                notes = session.notes or {}
                sessions_data.append({
                    'timestamp': session.started_at.isoformat() if session.started_at else datetime.now().isoformat(),
                    'course_id': session.course_id,
                    'lesson_id': session.lesson_id,
                    'duration_minutes': session.duration_minutes or 0,
                    'completion_percentage': notes.get('completion_percentage', 0),
                    'difficulty_level': notes.get('difficulty_level', 'beginner'),
                    'efficiency_score': self._calculate_efficiency_score(
                        session.duration_minutes or 0,
                        notes.get('completion_percentage', 0)
                    )
                })
            
            # Calculate metrics from database sessions
            performance_metrics = self._calculate_performance_metrics_from_db(sessions_data)
            learning_pace = self._calculate_learning_pace_from_db(sessions_data)
            skill_progression = self._calculate_skill_progression_from_db(sessions_data, db, user_id)
            time_analytics = self._calculate_time_analytics_from_db(sessions_data)
        
            return {
                'performance_metrics': performance_metrics,
                'learning_pace': learning_pace,
                'skill_progression': skill_progression,
                'time_analytics': time_analytics,
                'recent_sessions': sessions_data[-10:],  # Last 10 sessions
                'analytics_summary': self._generate_analytics_summary_from_data(
                    performance_metrics, learning_pace
                )
            }
        except Exception as e:
            logger.error(f"Error getting user analytics from database: {e}")
            return self._get_default_analytics()

    def _get_default_analytics(self) -> Dict[str, Any]:
        """Return default analytics for new users"""
        return {
            'performance_metrics': {
                'total_study_time_hours': 0,
                'average_completion_rate': 0,
                'learning_efficiency': 0,
                'learning_speed_lessons_per_hour': 0,
                'consistency_score': 0,
                'total_sessions': 0,
                'recent_sessions_count': 0
            },
            'learning_pace': {
                'weekly_pace': {'sessions_count': 0, 'total_time_hours': 0, 'avg_session_duration': 0},
                'monthly_pace': {'sessions_count': 0, 'total_time_hours': 0, 'avg_session_duration': 0},
                'pace_trend': 'insufficient_data'
            },
            'skill_progression': {},
            'time_analytics': {
                'peak_learning_hour': 0,
                'peak_learning_day': 'Monday',
                'hourly_distribution': {},
                'daily_distribution': {},
                'learning_streak_days': 0
            },
            'recent_sessions': [],
            'analytics_summary': {
                'learning_level': 'Beginner',
                'recommendation': 'Start your learning journey!',
                'next_goals': ['Complete your first lesson', 'Study for 30 minutes']
            }
        }

    def _generate_analytics_summary_from_data(self, performance_metrics: Dict, learning_pace: Dict) -> Dict[str, Any]:
        """Generate personalized analytics summary from calculated metrics"""
        # Determine learning level
        total_sessions = performance_metrics.get('total_sessions', 0)
        avg_completion = performance_metrics.get('average_completion_rate', 0)
        
        if total_sessions >= 50 and avg_completion >= 85:
            level = 'Expert'
        elif total_sessions >= 20 and avg_completion >= 75:
            level = 'Advanced'
        elif total_sessions >= 10 and avg_completion >= 65:
            level = 'Intermediate'
        elif total_sessions >= 3:
            level = 'Beginner'
        else:
            level = 'Novice'
        
        # Generate recommendations
        recommendations = []
        if performance_metrics.get('consistency_score', 0) < 50:
            recommendations.append('Try to study more consistently')
        if performance_metrics.get('learning_efficiency', 0) < 60:
            recommendations.append('Focus on completing lessons fully')
        if learning_pace.get('weekly_pace', {}).get('sessions_count', 0) < 3:
            recommendations.append('Increase your weekly study sessions')
        
        if not recommendations:
            recommendations.append('Great job! Keep up the excellent work!')
        
        return {
            'learning_level': level,
            'recommendation': recommendations[0] if recommendations else 'Keep learning!',
            'next_goals': recommendations[:3]
        }

# Global instance
analytics_service = AnalyticsService()
