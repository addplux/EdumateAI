/**
 * Analytics Tracker - Frontend utility for tracking learning analytics
 */

import { apiFetch } from './api';

export interface LearningSession {
  courseId: string;
  lessonId: string;
  durationMinutes: number;
  completionPercentage: number;
  difficultyLevel?: string;
}

export interface AnalyticsData {
  performance_metrics: {
    total_study_time_hours: number;
    average_completion_rate: number;
    learning_efficiency: number;
    learning_speed_lessons_per_hour: number;
    consistency_score: number;
    total_sessions: number;
    recent_sessions_count: number;
  };
  learning_pace: {
    weekly_pace: {
      sessions_count: number;
      total_time_hours: number;
      avg_session_duration: number;
    };
    monthly_pace: {
      sessions_count: number;
      total_time_hours: number;
      avg_session_duration: number;
    };
    pace_trend: string;
  };
  skill_progression: Record<string, {
    total_time: number;
    completion_rate: number;
    sessions_count: number;
    skill_level: number;
  }>;
  time_analytics: {
    peak_learning_hour: number;
    peak_learning_day: string;
    hourly_distribution: Record<string, number>;
    daily_distribution: Record<string, number>;
    learning_streak_days: number;
  };
  recent_sessions: any[];
  analytics_summary: {
    learning_level: string;
    recommendation: string;
    next_goals: string[];
  };
}

class AnalyticsTracker {
  private userId: string | null = null;

  setUserId(userId: string) {
    this.userId = userId;
  }

  /**
   * Track a learning session
   */
  async trackSession(session: LearningSession): Promise<any> {
    if (!this.userId) {
      console.warn('User ID not set for analytics tracking');
      return null;
    }

    try {
      const response = await apiFetch('/analytics/track-session', {
        method: 'POST',
        body: JSON.stringify(session),
        headers: {
          'Content-Type': 'application/json',
        },
      }, `?user_id=${this.userId}`);

      console.log('Session tracked successfully:', response);
      return response;
    } catch (error) {
      console.error('Error tracking session:', error);
      return null;
    }
  }

  /**
   * Get user analytics
   */
  async getUserAnalytics(): Promise<AnalyticsData | null> {
    if (!this.userId) {
      console.warn('User ID not set for analytics');
      return null;
    }

    try {
      const analytics = await apiFetch<AnalyticsData>(`/analytics/user/${this.userId}`);
      return analytics;
    } catch (error) {
      console.error('Error fetching analytics:', error);
      return null;
    }
  }

  /**
   * Get performance metrics
   */
  async getPerformanceMetrics(): Promise<any> {
    if (!this.userId) return null;

    try {
      const metrics = await apiFetch(`/analytics/performance/${this.userId}`);
      return metrics;
    } catch (error) {
      console.error('Error fetching performance metrics:', error);
      return null;
    }
  }

  /**
   * Get learning pace
   */
  async getLearningPace(): Promise<any> {
    if (!this.userId) return null;

    try {
      const pace = await apiFetch(`/analytics/pace/${this.userId}`);
      return pace;
    } catch (error) {
      console.error('Error fetching learning pace:', error);
      return null;
    }
  }

  /**
   * Get skill progression
   */
  async getSkillProgression(): Promise<any> {
    if (!this.userId) return null;

    try {
      const skills = await apiFetch(`/analytics/skills/${this.userId}`);
      return skills;
    } catch (error) {
      console.error('Error fetching skill progression:', error);
      return null;
    }
  }

  /**
   * Get time patterns
   */
  async getTimePatterns(): Promise<any> {
    if (!this.userId) return null;

    try {
      const patterns = await apiFetch(`/analytics/time-patterns/${this.userId}`);
      return patterns;
    } catch (error) {
      console.error('Error fetching time patterns:', error);
      return null;
    }
  }

  /**
   * Get learning recommendations
   */
  async getRecommendations(): Promise<any> {
    if (!this.userId) return null;

    try {
      const recommendations = await apiFetch(`/analytics/recommendations/${this.userId}`);
      return recommendations;
    } catch (error) {
      console.error('Error fetching recommendations:', error);
      return null;
    }
  }

  /**
   * Get progress trend
   */
  async getProgressTrend(days: number = 30): Promise<any> {
    if (!this.userId) return null;

    try {
      const trend = await apiFetch(`/analytics/progress-trend/${this.userId}?days=${days}`);
      return trend;
    } catch (error) {
      console.error('Error fetching progress trend:', error);
      return null;
    }
  }

  /**
   * Track video completion
   */
  async trackVideoCompletion(
    courseId: string,
    lessonId: string,
    durationMinutes: number,
    completionPercentage: number = 100
  ): Promise<any> {
    return this.trackSession({
      courseId,
      lessonId,
      durationMinutes,
      completionPercentage,
      difficultyLevel: 'beginner'
    });
  }

  /**
   * Track lesson start
   */
  async trackLessonStart(
    courseId: string,
    lessonId: string
  ): Promise<any> {
    return this.trackSession({
      courseId,
      lessonId,
      durationMinutes: 0,
      completionPercentage: 0,
      difficultyLevel: 'beginner'
    });
  }

  /**
   * Track lesson progress
   */
  async trackLessonProgress(
    courseId: string,
    lessonId: string,
    durationMinutes: number,
    completionPercentage: number
  ): Promise<any> {
    return this.trackSession({
      courseId,
      lessonId,
      durationMinutes,
      completionPercentage,
      difficultyLevel: 'beginner'
    });
  }
}

// Export singleton instance
export const analyticsTracker = new AnalyticsTracker();
