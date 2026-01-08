import React, { useEffect, useState, useRef, useCallback } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Dimensions, RefreshControl, Animated } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { TrendingUp, Calendar, Award, Target, Clock, BookOpen, Zap, Star, BarChart3, Activity, Timer, Brain, Play, CheckCircle2, Video, GraduationCap } from 'lucide-react-native';
import { apiFetch } from '../utils/api';
import { videoProgressTracker } from '../../utils/videoProgress';
import { useAuth } from '../../hooks/useAuth';

const { width } = Dimensions.get('window');

interface ProgressData {
  week: string;
  hoursStudied: number;
  coursesCompleted: number;
  quizScore: number;
}

interface Achievement {
  id: string;
  title: string;
  description: string;
  icon: React.ComponentType<any>;
  unlockedAt: string;
  color: string;
}

interface Skill {
  name: string;
  level: number;
  maxLevel: number;
  progress: number;
  color: string;
}

interface VideoProgress {
  video_id: string;
  course_id: string;
  title?: string;
  course_title?: string;
  watched_percentage: number;
  completed: boolean;
  last_updated?: string;
}

interface CurrentVideoTracking {
  videoId: string;
  courseId: string;
  title?: string;
  progress: number;
  currentTime: number;
  duration: number;
  isPlaying: boolean;
}

interface StudySession {
  id: string;
  course_id?: string;
  lesson_id?: string;
  duration_minutes: number;
  session_type: string;
  started_at: string;
  ended_at?: string;
  notes?: any;
  course_title?: string;
  lesson_title?: string;
}

interface ChatSession {
  id: string;
  user_id: string;
  course_id?: string;
  lesson_id?: string;
  title?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
  course_title?: string;
  lesson_title?: string;
  message_count?: number;
}

interface LearningActivity {
  id: string;
  activity_type: 'study_session' | 'tutor_chat' | 'video_watch' | 'lesson_complete' | 'quiz_take';
  title: string;
  description?: string;
  course_id?: string;
  lesson_id?: string;
  course_title?: string;
  lesson_title?: string;
  duration_minutes?: number;
  timestamp: string;
  icon?: string;
  color?: string;
}

export default function Progress() {
  const { user } = useAuth();
  const [selectedPeriod, setSelectedPeriod] = useState<'week' | 'month' | 'year'>('week');
  const [serverOverview, setServerOverview] = useState<any | null>(null);
  const [analyticsData, setAnalyticsData] = useState<any | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);
  const [currentVideo, setCurrentVideo] = useState<CurrentVideoTracking | null>(null);
  const [recentVideos, setRecentVideos] = useState<VideoProgress[]>([]);
  const [allVideosProgress, setAllVideosProgress] = useState<VideoProgress[]>([]);
  const [studyHistory, setStudyHistory] = useState<StudySession[]>([]);
  const [chatSessions, setChatSessions] = useState<ChatSession[]>([]);
  const [allActivities, setAllActivities] = useState<LearningActivity[]>([]);
  const [studyHistoryLoading, setStudyHistoryLoading] = useState(false);
  const progressAnimationRef = useRef<Animated.Value>(new Animated.Value(0));
  const progressUpdateIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const callbackIdRef = useRef<string>('progress-screen-callback');

  // Load chat sessions (tutor AI, programming Q&A)
  const loadChatSessions = useCallback(async () => {
    try {
      const response = await apiFetch<ChatSession[]>('/tutor/chat/sessions');
      
      if (response && Array.isArray(response)) {
        // Sort by updated_at (most recent first)
        const sorted = [...response].sort((a, b) => {
          const timeA = new Date(a.updated_at).getTime();
          const timeB = new Date(b.updated_at).getTime();
          return timeB - timeA;
        });
        
        setChatSessions(sorted);
        console.log('Chat sessions loaded:', sorted.length, 'sessions');
      }
    } catch (error: any) {
      console.error('Error loading chat sessions:', error);
      setChatSessions([]);
    }
  }, []);

  // Load study history from backend
  const loadStudyHistory = useCallback(async () => {
    try {
      setStudyHistoryLoading(true);
      const response = await apiFetch<{ sessions: StudySession[] }>('/progress/study-sessions?limit=50');
      
      if (response && response.sessions) {
        // Sort by started_at (most recent first)
        const sorted = [...response.sessions].sort((a, b) => {
          const timeA = new Date(a.started_at).getTime();
          const timeB = new Date(b.started_at).getTime();
          return timeB - timeA;
        });
        
        setStudyHistory(sorted);
        console.log('Study history loaded:', sorted.length, 'sessions');
      }
    } catch (error: any) {
      console.error('Error loading study history:', error);
      // Don't show error to user, just log it
      setStudyHistory([]);
    } finally {
      setStudyHistoryLoading(false);
    }
  }, []);

  // Combine all learning activities into unified timeline
  const combineAllActivities = useCallback(() => {
    const activities: LearningActivity[] = [];

    // Add study sessions
    studyHistory.forEach(session => {
      activities.push({
        id: `study-${session.id}`,
        activity_type: 'study_session',
        title: session.course_title || `Course ${session.course_id || 'General'}`,
        description: session.lesson_title || `${session.session_type} session`,
        course_id: session.course_id,
        lesson_id: session.lesson_id,
        course_title: session.course_title,
        lesson_title: session.lesson_title,
        duration_minutes: session.duration_minutes,
        timestamp: session.started_at,
        icon: '📚',
        color: getSessionTypeColor(session.session_type)
      });
    });

    // Add chat sessions (tutor AI, programming Q&A)
    chatSessions.forEach(session => {
      activities.push({
        id: `chat-${session.id}`,
        activity_type: 'tutor_chat',
        title: session.title || 'AI Tutor Session',
        description: session.message_count ? `${session.message_count} messages` : 'Programming Q&A with AI',
        course_id: session.course_id,
        lesson_id: session.lesson_id,
        course_title: session.course_title,
        lesson_title: session.lesson_title,
        timestamp: session.updated_at,
        icon: '🤖',
        color: '#8B5CF6'
      });
    });

    // Add video watching activities
    allVideosProgress.forEach(video => {
      if (video.last_updated) {
        activities.push({
          id: `video-${video.video_id}`,
          activity_type: 'video_watch',
          title: video.title || `Video ${video.video_id}`,
          description: `${(video.watched_percentage || 0).toFixed(0)}% watched • ${video.course_title || video.course_id}`,
          course_id: video.course_id,
          course_title: video.course_title,
          timestamp: video.last_updated,
          icon: '📹',
          color: '#0066CC'
        });
      }
    });

    // Sort all activities by timestamp (most recent first)
    const sorted = activities.sort((a, b) => {
      const timeA = new Date(a.timestamp).getTime();
      const timeB = new Date(b.timestamp).getTime();
      return timeB - timeA;
    });

    setAllActivities(sorted);
  }, [studyHistory, chatSessions, allVideosProgress]);

  // Load all videos progress from backend
  const loadAllVideosProgress = useCallback(async () => {
    try {
      const userId = user?.id || 'anonymous';
      const response = await apiFetch<any>(`/api/v1/video-progress/user/progress`);
      
      console.log('Progress API response:', response); // Debug log
      
      if (response && response.progress) {
        // Convert progress object to array
        const videos: VideoProgress[] = [];
        Object.entries(response.progress).forEach(([courseId, courseData]: [string, any]) => {
          // Handle both nested structure and flat structure
          if (courseData && typeof courseData === 'object') {
            if (courseData.videos && typeof courseData.videos === 'object') {
              Object.entries(courseData.videos).forEach(([videoId, videoData]: [string, any]) => {
                videos.push({
                  video_id: videoId,
                  course_id: courseId,
                  watched_percentage: videoData.watched_percentage || 0,
                  completed: videoData.completed || false,
                  last_updated: videoData.last_updated || videoData.last_updated_at
                });
              });
            } else if (courseData.video_id || courseData.watched_percentage !== undefined) {
              // Single video object
              videos.push({
                video_id: courseData.video_id || courseId,
                course_id: courseId,
                watched_percentage: courseData.watched_percentage || 0,
                completed: courseData.completed || false,
                last_updated: courseData.last_updated || courseData.last_updated_at
              });
            }
          }
        });
        
        // Sort by last updated (most recent first)
        videos.sort((a, b) => {
          const timeA = a.last_updated ? new Date(a.last_updated).getTime() : 0;
          const timeB = b.last_updated ? new Date(b.last_updated).getTime() : 0;
          return timeB - timeA;
        });
        
        console.log('Processed videos:', videos); // Debug log
        setAllVideosProgress(videos);
        setRecentVideos(videos.slice(0, 10)); // Show top 10 most recent
      } else if (Array.isArray(response)) {
        // If response is already an array
        setAllVideosProgress(response);
        setRecentVideos(response.slice(0, 10));
      }
    } catch (error: any) {
      console.error('Error loading videos progress:', error);
      // Show error message in console but don't crash
      if (error?.message) {
        console.error('Error details:', error.message);
      }
    }
  }, [user?.id]);

  // Subscribe to real-time progress updates
  useEffect(() => {
    // Set up callback for real-time progress updates
    const progressCallback = (progress: number) => {
      console.log('Progress callback fired:', progress); // Debug log
      const tracking = videoProgressTracker.getCurrentTracking();
      console.log('Current tracking:', tracking); // Debug log
      
      if (tracking) {
        const currentTime = (progress / 100) * tracking.totalDuration;
        setCurrentVideo({
          videoId: tracking.videoId,
          courseId: tracking.courseId,
          progress: progress,
          currentTime: currentTime,
          duration: tracking.totalDuration,
          isPlaying: true
        });

        // Animate progress bar
        Animated.timing(progressAnimationRef.current, {
          toValue: progress,
          duration: 300,
          useNativeDriver: false,
        }).start();

        // Update in the recent videos list
        setRecentVideos(prev => {
          const updated = [...prev];
          const index = updated.findIndex(
            v => v.video_id === tracking.videoId && v.course_id === tracking.courseId
          );
          if (index >= 0) {
            updated[index] = {
              ...updated[index],
              watched_percentage: progress,
              completed: progress >= 90
            };
          } else {
            // Add new video to the list
            updated.unshift({
              video_id: tracking.videoId,
              course_id: tracking.courseId,
              watched_percentage: progress,
              completed: progress >= 90
            });
          }
          return updated.slice(0, 10); // Keep only top 10
        });
      }
    };

    console.log('Registering progress callback:', callbackIdRef.current); // Debug log
    videoProgressTracker.addProgressCallback(callbackIdRef.current, progressCallback);

    // Also check current tracking on mount
    const tracking = videoProgressTracker.getCurrentTracking();
    if (tracking) {
      console.log('Found existing tracking on mount:', tracking);
    }

    return () => {
      console.log('Removing progress callback'); // Debug log
      videoProgressTracker.removeProgressCallback(callbackIdRef.current);
    };
  }, []);

  // Poll for progress updates every 5 seconds
  useEffect(() => {
    // Initial load
    loadAllVideosProgress();
    loadStudyHistory();
    loadChatSessions();

    // Set up polling
    progressUpdateIntervalRef.current = setInterval(() => {
      loadAllVideosProgress();
    }, 5000); // Update every 5 seconds

    return () => {
      if (progressUpdateIntervalRef.current) {
        clearInterval(progressUpdateIntervalRef.current);
      }
    };
  }, [loadAllVideosProgress, loadStudyHistory, loadChatSessions]);

  // Combine all activities whenever data changes
  useEffect(() => {
    combineAllActivities();
  }, [combineAllActivities]);

  const loadAnalyticsData = async () => {
    try {
      setLoadError(null);
      
      // Load both progress overview and analytics
      const userId = user?.id || 'anonymous';
      
      // Fetch both in parallel, but handle errors gracefully
      const [overview, analytics] = await Promise.allSettled([
        apiFetch<any>('/progress/overview'),
        apiFetch<any>(`/analytics/user/${userId}`).catch(err => {
          console.warn('Analytics API not available, using fallback:', err);
          return null;
        })
      ]);
      
      // Handle overview result
      if (overview.status === 'fulfilled') {
        setServerOverview(overview.value);
      } else {
        console.error('Error loading overview:', overview.reason);
      }
      
      // Handle analytics result
      if (analytics.status === 'fulfilled' && analytics.value) {
        setAnalyticsData(analytics.value);
        console.log('Analytics data loaded:', analytics.value);
      } else {
        console.warn('Analytics data not available, using server overview');
        // Use server overview as fallback for analytics
        if (overview.status === 'fulfilled' && overview.value) {
          setAnalyticsData({
            performance_metrics: {
              total_study_time_hours: (overview.value.total_study_time_minutes || 0) / 60,
              average_completion_rate: overview.value.completion_rate || 0,
              learning_efficiency: 0,
            },
            time_analytics: {
              learning_streak_days: overview.value.current_streak || 0,
            }
          });
        }
      }
      
      // Also reload videos progress, study history, and chat sessions on refresh
      await Promise.all([
        loadAllVideosProgress(),
        loadStudyHistory(),
        loadChatSessions()
      ]);
    } catch (e: any) {
      setLoadError(e?.message || 'Failed to load data');
      console.error('Error loading analytics:', e);
      
      // Set default/empty analytics on error
      setAnalyticsData(null);
    }
  };

  const onRefresh = async () => {
    setRefreshing(true);
    await loadAnalyticsData();
    setRefreshing(false);
  };

  useEffect(() => {
    loadAnalyticsData();
  }, [user?.id]); // Reload when user changes

  const weeklyData: ProgressData[] = [
    { week: 'Mon', hoursStudied: 2.5, coursesCompleted: 1, quizScore: 85 },
    { week: 'Tue', hoursStudied: 1.8, coursesCompleted: 0, quizScore: 0 },
    { week: 'Wed', hoursStudied: 3.2, coursesCompleted: 2, quizScore: 92 },
    { week: 'Thu', hoursStudied: 2.1, coursesCompleted: 1, quizScore: 78 },
    { week: 'Fri', hoursStudied: 4.0, coursesCompleted: 3, quizScore: 95 },
    { week: 'Sat', hoursStudied: 1.5, coursesCompleted: 1, quizScore: 88 },
    { week: 'Sun', hoursStudied: 2.8, coursesCompleted: 2, quizScore: 91 },
  ];

  const achievements: Achievement[] = [
    {
      id: '1',
      title: '🎯 First Code',
      description: 'Wrote your first JavaScript program 💻',
      icon: BookOpen,
      unlockedAt: '2 weeks ago',
      color: '#1e3a8a'
    },
    {
      id: '2',
      title: '⚡ Quick Learner',
      description: 'Completed 5 coding courses in one week 🚀',
      icon: Zap,
      unlockedAt: '1 week ago',
      color: '#00A896'
    },
    {
      id: '3',
      title: '🔥 Streak Master',
      description: 'Maintained a 10-day coding streak 💪',
      icon: Target,
      unlockedAt: '3 days ago',
      color: '#FF6B35'
    },
    {
      id: '4',
      title: '🏆 Bug Hunter',
      description: 'Fixed 10 coding errors successfully 🎉',
      icon: Award,
      unlockedAt: '1 day ago',
      color: '#8B5CF6'
    }
  ];

  const skills: Skill[] = [
    { name: 'JavaScript', level: 3, maxLevel: 5, progress: 65, color: '#0066CC' },
    { name: 'React', level: 2, maxLevel: 5, progress: 35, color: '#00A896' },
    { name: 'Problem Solving', level: 2, maxLevel: 5, progress: 42, color: '#FF6B35' },
    { name: 'Debugging', level: 1, maxLevel: 5, progress: 18, color: '#8B5CF6' },
    { name: 'Algorithms', level: 2, maxLevel: 5, progress: 28, color: '#10B981' },
  ];

  const totalHoursThisWeek = serverOverview?.total_study_time_minutes ?? weeklyData.reduce((sum, day) => sum + day.hoursStudied, 0);
  const totalCoursesCompleted = serverOverview?.completed_courses ?? weeklyData.reduce((sum, day) => sum + day.coursesCompleted, 0);
  const averageQuizScore = serverOverview?.average_quiz_score ?? Math.round(
    weeklyData.filter(day => day.quizScore > 0).reduce((sum, day) => sum + day.quizScore, 0) /
    Math.max(1, weeklyData.filter(day => day.quizScore > 0).length)
  );

  const maxHours = Math.max(...weeklyData.map(d => d.hoursStudied));

  const renderStatCard = (title: string, value: string, subtitle: string, icon: React.ComponentType<any>, color: string) => (
    <View style={styles.statCard}>
      <LinearGradient
        colors={[color + '15', color + '05']}
        style={styles.statCardGradient}
      >
        <View style={[styles.statIcon, { backgroundColor: color + '20' }]}>
          {React.createElement(icon, { size: 20, color })}
        </View>
        <Text style={styles.statValue}>{value}</Text>
        <Text style={styles.statTitle}>{title}</Text>
        <Text style={styles.statSubtitle}>{subtitle}</Text>
      </LinearGradient>
    </View>
  );

  const renderProgressBar = (day: ProgressData, index: number) => (
    <View key={index} style={styles.chartBarContainer}>
      <View style={styles.chartBar}>
        <LinearGradient
          colors={['#1e3a8a', '#1e40af']}
          style={[styles.chartBarFill, { height: `${(day.hoursStudied / maxHours) * 100}%` }]}
        />
      </View>
      <Text style={styles.chartLabel}>{day.week}</Text>
      <Text style={styles.chartValue}>{day.hoursStudied}h</Text>
    </View>
  );

  const renderSkillBar = (skill: Skill) => (
    <View key={skill.name} style={styles.skillContainer}>
      <View style={styles.skillHeader}>
        <Text style={styles.skillName}>{skill.name}</Text>
        <View style={styles.skillLevelContainer}>
          <Text style={styles.skillLevelText}>Level {skill.level}</Text>
          <View style={styles.skillStars}>
            {[...Array(skill.maxLevel)].map((_, index) => (
              <Star
                key={index}
                size={12}
                color={index < skill.level ? skill.color : '#e2e8f0'}
                fill={index < skill.level ? skill.color : 'transparent'}
              />
            ))}
          </View>
        </View>
      </View>
      <View style={styles.skillProgressBar}>
        <LinearGradient
          colors={[skill.color, skill.color + 'CC']}
          style={[styles.skillProgressFill, { width: `${skill.progress}%` }]}
        />
      </View>
      <Text style={styles.skillProgressText}>{skill.progress}% to Level {skill.level + 1}</Text>
    </View>
  );

  const renderAchievement = (achievement: Achievement) => (
    <View key={achievement.id} style={styles.achievementCard}>
      <LinearGradient
        colors={[achievement.color + '15', achievement.color + '05']}
        style={styles.achievementGradient}
      >
        <View style={[styles.achievementIcon, { backgroundColor: achievement.color + '20' }]}>
          <achievement.icon size={24} color={achievement.color} />
        </View>
        <View style={styles.achievementContent}>
          <Text style={styles.achievementTitle}>{achievement.title}</Text>
          <Text style={styles.achievementDescription}>{achievement.description}</Text>
          <Text style={styles.achievementDate}>{achievement.unlockedAt}</Text>
        </View>
      </LinearGradient>
    </View>
  );

  const formatTime = (seconds: number): string => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const renderCurrentVideo = () => {
    if (!currentVideo) return null;

    const progressWidth = progressAnimationRef.current.interpolate({
      inputRange: [0, 100],
      outputRange: ['0%', '100%'],
      extrapolate: 'clamp',
    });

  return (
      <View style={styles.currentVideoSection}>
        <View style={styles.currentVideoHeader}>
          <View style={styles.currentVideoTitleRow}>
            <Play size={20} color="#0066CC" />
            <Text style={styles.currentVideoTitle}>Currently Playing</Text>
          </View>
          {currentVideo.isPlaying && (
            <View style={styles.liveIndicator}>
              <View style={styles.liveDot} />
              <Text style={styles.liveText}>LIVE</Text>
            </View>
          )}
        </View>
        <View style={styles.currentVideoCard}>
          <View style={styles.currentVideoInfo}>
            <Text style={styles.currentVideoName} numberOfLines={1}>
              {currentVideo.title || `Video ${currentVideo.videoId}`}
            </Text>
            <Text style={styles.currentVideoCourse} numberOfLines={1}>
              Course: {currentVideo.courseId}
            </Text>
          </View>
          <View style={styles.currentVideoProgressContainer}>
            <View style={styles.currentVideoProgressBar}>
              <Animated.View
                style={[
                  styles.currentVideoProgressFill,
                  { width: progressWidth }
                ]}
              />
            </View>
            <View style={styles.currentVideoProgressInfo}>
              <Text style={styles.currentVideoProgressText}>
                {currentVideo.progress.toFixed(1)}%
              </Text>
              <Text style={styles.currentVideoTimeText}>
                {formatTime(currentVideo.currentTime)} / {formatTime(currentVideo.duration)}
              </Text>
            </View>
          </View>
        </View>
      </View>
    );
  };

  const formatDate = (dateString: string): string => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffHours < 24) return `${diffHours}h ago`;
    if (diffDays === 1) return 'Yesterday';
    if (diffDays < 7) return `${diffDays}d ago`;
    
    // For older dates, show formatted date
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: date.getFullYear() !== now.getFullYear() ? 'numeric' : undefined });
  };

  const formatDuration = (minutes: number): string => {
    if (minutes < 60) {
      return `${minutes}m`;
    }
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    return mins > 0 ? `${hours}h ${mins}m` : `${hours}h`;
  };

  const getSessionTypeIcon = (type: string) => {
    switch (type?.toLowerCase()) {
      case 'quiz':
        return Brain;
      case 'exercise':
        return Activity;
      case 'review':
        return BookOpen;
      default:
        return Video;
    }
  };

  const getSessionTypeColor = (type: string): string => {
    switch (type?.toLowerCase()) {
      case 'quiz':
        return '#8B5CF6';
      case 'exercise':
        return '#10b981';
      case 'review':
        return '#3b82f6';
      default:
        return '#0066CC';
    }
  };

  const getActivityIcon = (type: string) => {
    switch (type) {
      case 'tutor_chat':
        return Brain;
      case 'video_watch':
        return Video;
      case 'lesson_complete':
        return CheckCircle2;
      case 'quiz_take':
        return Target;
      default:
        return BookOpen;
    }
  };

  const renderStudyHistory = () => {
    // Show combined activities if available, otherwise show study sessions only
    const displayActivities = allActivities.length > 0 ? allActivities : studyHistory.map(s => ({
      id: s.id,
      activity_type: 'study_session' as const,
      title: s.course_title || `Course ${s.course_id || 'General'}`,
      description: s.lesson_title || `${s.session_type} session`,
      course_id: s.course_id,
      lesson_id: s.lesson_id,
      course_title: s.course_title,
      lesson_title: s.lesson_title,
      duration_minutes: s.duration_minutes,
      timestamp: s.started_at,
      icon: '📚',
      color: getSessionTypeColor(s.session_type)
    }));

    return (
      <View style={styles.studyHistorySection}>
        <View style={styles.studyHistoryHeader}>
          <View style={styles.studyHistoryTitleRow}>
            <Clock size={20} color="#0066CC" />
            <Text style={styles.sectionTitle}>📚 Complete Learning History</Text>
          </View>
          {studyHistoryLoading && (
            <Text style={styles.loadingText}>Loading...</Text>
          )}
        </View>
        
        {displayActivities.length === 0 && !studyHistoryLoading ? (
          <View style={styles.emptyStateCard}>
            <Text style={styles.emptyStateText}>No learning activities yet</Text>
            <Text style={styles.emptyStateSubtext}>Your study sessions, tutor chats, and video watches will appear here</Text>
          </View>
        ) : (
          <View style={styles.studyHistoryList}>
            {displayActivities.map((activity, index) => {
              const ActivityIcon = getActivityIcon(activity.activity_type);
              const activityColor = activity.color || '#0066CC';
              const isLast = index === displayActivities.length - 1;
              const displayDuration = activity.duration_minutes 
                ? formatDuration(activity.duration_minutes) 
                : null;
              
              return (
                <View key={activity.id} style={styles.studyHistoryItem}>
                  <View style={styles.studyHistoryTimeline}>
                    <View style={[styles.studyHistoryDot, { backgroundColor: activityColor }]} />
                    {!isLast && <View style={styles.studyHistoryLine} />}
                  </View>
                  <View style={styles.studyHistoryContent}>
                    <View style={styles.studyHistoryContentHeader}>
                      <View style={[styles.studyHistoryIconContainer, { backgroundColor: activityColor + '15' }]}>
                        <ActivityIcon size={16} color={activityColor} />
                      </View>
                      <View style={styles.studyHistoryInfo}>
                        <Text style={styles.studyHistoryCourse} numberOfLines={1}>
                          {activity.title}
                        </Text>
                        {activity.description && (
                          <Text style={styles.studyHistoryLesson} numberOfLines={1}>
                            {activity.description}
                          </Text>
                        )}
                        {activity.course_title && activity.description && !activity.description.includes(activity.course_title) && (
                          <Text style={[styles.studyHistoryLesson, { fontSize: 11, marginTop: 2 }]} numberOfLines={1}>
                            {activity.course_title}
                          </Text>
                        )}
                      </View>
                      <View style={styles.studyHistoryMeta}>
                        {displayDuration && (
                          <Text style={styles.studyHistoryDuration}>
                            {displayDuration}
                          </Text>
                        )}
                        <Text style={styles.studyHistoryTime}>
                          {formatDate(activity.timestamp)}
                        </Text>
                      </View>
                    </View>
                    <View style={styles.studyHistoryBadge}>
                      <Text style={[styles.studyHistoryBadgeText, { color: activityColor }]}>
                        {activity.activity_type === 'tutor_chat' ? 'AI Tutor' :
                         activity.activity_type === 'video_watch' ? 'Video' :
                         activity.activity_type === 'lesson_complete' ? 'Lesson' :
                         activity.activity_type === 'quiz_take' ? 'Quiz' :
                         activity.activity_type === 'study_session' ? 'Study' : 'Activity'}
                      </Text>
                    </View>
                  </View>
                </View>
              );
            })}
          </View>
        )}
      </View>
    );
  };

  const renderRecentVideos = () => {
    // Always show the section, even if empty, so user knows it's working
    return (
      <View style={styles.recentVideosSection}>
        <Text style={styles.sectionTitle}>📹 Recent Videos</Text>
        {recentVideos.length === 0 ? (
          <View style={styles.emptyStateCard}>
            <Text style={styles.emptyStateText}>No videos watched yet</Text>
            <Text style={styles.emptyStateSubtext}>Start watching videos to see your progress here</Text>
          </View>
        ) : (
          recentVideos.map((video, index) => (
            <View key={`${video.video_id}-${video.course_id}-${index}`} style={styles.videoProgressCard}>
              <View style={styles.videoProgressHeader}>
                <View style={styles.videoProgressInfo}>
                  <Text style={styles.videoProgressTitle} numberOfLines={1}>
                    {video.title || `Video ${video.video_id}`}
                  </Text>
                  <Text style={styles.videoProgressCourse} numberOfLines={1}>
                    {video.course_title || `Course ${video.course_id}`}
                  </Text>
                </View>
                {video.completed ? (
                  <CheckCircle2 size={24} color="#10b981" />
                ) : (
                  <Text style={styles.videoProgressPercentage}>
                    {video.watched_percentage.toFixed(0)}%
                  </Text>
                )}
              </View>
              <View style={styles.videoProgressBarContainer}>
                <View style={styles.videoProgressBar}>
                  <LinearGradient
                    colors={video.completed ? ['#10b981', '#059669'] : ['#0066CC', '#0052A3']}
                    style={[styles.videoProgressBarFill, { width: `${Math.min(video.watched_percentage, 100)}%` }]}
                    start={{ x: 0, y: 0 }}
                    end={{ x: 1, y: 0 }}
                  />
                </View>
              </View>
              {video.last_updated && (
                <Text style={styles.videoProgressTime}>
                  Updated: {new Date(video.last_updated).toLocaleString()}
                </Text>
              )}
            </View>
          ))
        )}
      </View>
    );
  };

  return (
    <ScrollView 
      style={styles.container} 
      showsVerticalScrollIndicator={false}
      refreshControl={
        <RefreshControl refreshing={refreshing} onRefresh={onRefresh} />
      }
    >
      {/* Header */}
      <LinearGradient
        colors={['#0066CC', '#0052A3']}
        style={styles.header}
      >
        <Text style={styles.title}>📈 Your Coding Progress</Text>
        <Text style={styles.subtitle}>Track your programming learning journey 🎯</Text>
      </LinearGradient>

      {/* Real-Time Current Video */}
      {renderCurrentVideo()}

      {/* Recent Videos Progress */}
      {renderRecentVideos()}

      {/* Study History */}
      {renderStudyHistory()}

      {/* Real Analytics Overview */}
      <View style={styles.statsSection}>
        <Text style={styles.sectionTitle}>📊 Performance Analytics</Text>
        {loadError && (
          <View style={styles.errorBanner}>
            <Text style={styles.errorBannerText}>⚠️ {loadError}</Text>
          </View>
        )}
        <View style={styles.statsGrid}>
          {renderStatCard(
            '⏰ Study Time', 
            analyticsData?.performance_metrics?.total_study_time_hours 
              ? `${analyticsData.performance_metrics.total_study_time_hours.toFixed(1)}h`
              : serverOverview?.total_study_time_minutes 
                ? `${(serverOverview.total_study_time_minutes / 60).toFixed(1)}h`
                : '0h',
            'Total', 
            Clock, 
            '#1e3a8a'
          )}
          {renderStatCard(
            '🎯 Completion', 
            analyticsData?.performance_metrics?.average_completion_rate !== undefined
              ? `${analyticsData.performance_metrics.average_completion_rate.toFixed(1)}%`
              : serverOverview?.completion_rate !== undefined
                ? `${serverOverview.completion_rate.toFixed(1)}%`
                : '0%',
            'Average', 
            Target, 
            '#00A896'
          )}
          {renderStatCard(
            '⚡ Efficiency', 
            analyticsData?.performance_metrics?.learning_efficiency !== undefined
              ? `${analyticsData.performance_metrics.learning_efficiency.toFixed(1)}`
              : '0.0',
            'Score', 
            Zap, 
            '#FF6B35'
          )}
          {renderStatCard(
            '🔥 Streak', 
            analyticsData?.time_analytics?.learning_streak_days !== undefined
              ? `${analyticsData.time_analytics.learning_streak_days}`
              : serverOverview?.current_streak !== undefined
                ? `${serverOverview.current_streak}`
                : '0',
            'Days', 
            TrendingUp, 
            '#8B5CF6'
          )}
        </View>
      </View>

      {/* Learning Pace Analytics */}
      {analyticsData?.learning_pace && (
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>🚀 Learning Pace</Text>
        <View style={styles.analyticsCard}>
          <View style={styles.analyticsRow}>
            <View style={styles.analyticsItem}>
              <Text style={styles.analyticsLabel}>This Week</Text>
              <Text style={styles.analyticsValue}>
                  {analyticsData.learning_pace.weekly_pace?.sessions_count || 0} sessions
              </Text>
              <Text style={styles.analyticsSubtext}>
                  {analyticsData.learning_pace.weekly_pace?.total_time_hours || 0}h total
              </Text>
            </View>
            <View style={styles.analyticsItem}>
              <Text style={styles.analyticsLabel}>This Month</Text>
              <Text style={styles.analyticsValue}>
                  {analyticsData.learning_pace.monthly_pace?.sessions_count || 0} sessions
              </Text>
              <Text style={styles.analyticsSubtext}>
                  {analyticsData.learning_pace.monthly_pace?.total_time_hours || 0}h total
              </Text>
            </View>
          </View>
            {analyticsData.learning_pace.pace_trend && (
          <View style={styles.paceTrend}>
            <Text style={styles.paceTrendLabel}>Pace Trend:</Text>
            <Text style={[
              styles.paceTrendValue,
                  { color: analyticsData.learning_pace.pace_trend === 'accelerating' ? '#10b981' : 
                          analyticsData.learning_pace.pace_trend === 'slowing_down' ? '#ef4444' : '#6b7280' }
            ]}>
                  {analyticsData.learning_pace.pace_trend === 'accelerating' ? '📈 Accelerating' :
                   analyticsData.learning_pace.pace_trend === 'slowing_down' ? '📉 Slowing Down' : '📊 Steady'}
            </Text>
          </View>
            )}
        </View>
      </View>
      )}

      {/* Skill Progression */}
      {Object.keys(analyticsData?.skill_progression || {}).length > 0 && (
        <View style={styles.section}>
          <Text style={styles.sectionTitle}>🎓 Skill Progression</Text>
          {Object.entries(analyticsData?.skill_progression || {}).map(([courseId, skill]: [string, any]) => (
            <View key={courseId} style={styles.skillCard}>
              <View style={styles.skillCardHeader}>
                <Text style={styles.skillCardName}>Course {courseId}</Text>
                <Text style={styles.skillCardLevel}>Level {skill.skill_level || 1}/5</Text>
              </View>
              <View style={styles.skillCardProgress}>
                <View style={styles.skillCardProgressBar}>
                  <View style={[styles.skillCardProgressFill, { width: `${(skill.skill_level || 1) * 20}%` }]} />
                </View>
                <Text style={styles.skillStats}>
                  {skill.sessions_count || 0} sessions • {skill.completion_rate?.toFixed(1) || 0}% completion
                </Text>
              </View>
            </View>
          ))}
        </View>
      )}

      {/* Time Analytics */}
      {analyticsData?.time_analytics && (analyticsData.time_analytics.peak_learning_hour !== undefined || analyticsData.time_analytics.peak_learning_day) && (
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>⏰ Learning Patterns</Text>
        <View style={styles.timeAnalyticsCard}>
          <View style={styles.timeAnalyticsRow}>
              {analyticsData.time_analytics.peak_learning_hour !== undefined && (
            <View style={styles.timeAnalyticsItem}>
              <Clock size={20} color="#3b82f6" />
              <Text style={styles.timeAnalyticsLabel}>Peak Hour</Text>
              <Text style={styles.timeAnalyticsValue}>
                    {analyticsData.time_analytics.peak_learning_hour}:00
              </Text>
            </View>
              )}
              {analyticsData.time_analytics.peak_learning_day && (
            <View style={styles.timeAnalyticsItem}>
              <Calendar size={20} color="#10b981" />
              <Text style={styles.timeAnalyticsLabel}>Peak Day</Text>
              <Text style={styles.timeAnalyticsValue}>
                    {analyticsData.time_analytics.peak_learning_day}
              </Text>
            </View>
              )}
          </View>
        </View>
      </View>
      )}

      {/* Recommendations */}
      {analyticsData?.analytics_summary && (
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>💡 Personalized Recommendations</Text>
        <View style={styles.recommendationsCard}>
          <Text style={styles.recommendationText}>
              {analyticsData.analytics_summary.recommendation || 'Keep up the great work!'}
          </Text>
            {analyticsData.analytics_summary.next_goals && analyticsData.analytics_summary.next_goals.length > 0 && (
          <View style={styles.goalsList}>
                {analyticsData.analytics_summary.next_goals.map((goal: string, index: number) => (
              <View key={index} style={styles.goalItem}>
                <Text style={styles.goalText}>• {goal}</Text>
              </View>
            ))}
          </View>
            )}
        </View>
      </View>
      )}

      {/* Learning Chart */}
      <View style={styles.section}>
        <View style={styles.chartHeader}>
          <Text style={styles.sectionTitle}>📊 Daily Coding Hours</Text>
          <View style={styles.periodSelector}>
            {['week', 'month', 'year'].map((period) => (
              <TouchableOpacity
                key={period}
                style={[
                  styles.periodButton,
                  selectedPeriod === period && styles.periodButtonActive
                ]}
                onPress={() => setSelectedPeriod(period as any)}
              >
                <Text style={[
                  styles.periodButtonText,
                  selectedPeriod === period && styles.periodButtonTextActive
                ]}>
                  {period === 'week' ? '📅 Week' : period === 'month' ? '📆 Month' : '🗓️ Year'}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </View>
        
        <View style={styles.chart}>
          {weeklyData.map(renderProgressBar)}
        </View>
      </View>

      {/* Skills Progress */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>🎓 Programming Skills</Text>
        {skills.map(renderSkillBar)}
      </View>

      {/* Recent Achievements */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>🏅 Recent Achievements</Text>
        {achievements.map(renderAchievement)}
      </View>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  header: {
    paddingTop: 60,
    paddingBottom: 30,
    paddingHorizontal: 20,
  },
  title: {
    fontSize: 24,
    fontWeight: '700',
    color: '#ffffff',
    marginBottom: 4,
  },
  subtitle: {
    fontSize: 16,
    color: '#e2e8f0',
  },
  statsSection: {
    paddingHorizontal: 20,
    marginTop: 24,
  },
  section: {
    paddingHorizontal: 20,
    marginTop: 32,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#1e293b',
    marginBottom: 16,
  },
  statsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
  },
  statCard: {
    width: (width - 56) / 2,
  },
  statCardGradient: {
    padding: 16,
    borderRadius: 16,
    backgroundColor: '#ffffff',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  statIcon: {
    width: 36,
    height: 36,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 12,
  },
  statValue: {
    fontSize: 24,
    fontWeight: '700',
    color: '#1e293b',
    marginBottom: 2,
  },
  statTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#64748b',
    marginBottom: 2,
  },
  statSubtitle: {
    fontSize: 12,
    color: '#94a3b8',
  },
  chartHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 24,
  },
  periodSelector: {
    flexDirection: 'row',
    backgroundColor: '#f1f5f9',
    borderRadius: 8,
    padding: 2,
  },
  periodButton: {
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 6,
  },
  periodButtonActive: {
    backgroundColor: '#ffffff',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.1,
    shadowRadius: 2,
    elevation: 1,
  },
  periodButtonText: {
    fontSize: 12,
    color: '#64748b',
    fontWeight: '500',
  },
  periodButtonTextActive: {
    color: '#1e3a8a',
    fontWeight: '600',
  },
  chart: {
    flexDirection: 'row',
    alignItems: 'flex-end',
    justifyContent: 'space-between',
    height: 200,
    backgroundColor: '#ffffff',
    borderRadius: 16,
    padding: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  chartBarContainer: {
    flex: 1,
    alignItems: 'center',
    height: '100%',
  },
  chartBar: {
    width: 24,
    height: 120,
    backgroundColor: '#f1f5f9',
    borderRadius: 12,
    overflow: 'hidden',
    justifyContent: 'flex-end',
    marginBottom: 8,
  },
  chartBarFill: {
    width: '100%',
    borderRadius: 12,
  },
  chartLabel: {
    fontSize: 12,
    fontWeight: '500',
    color: '#64748b',
    marginBottom: 4,
  },
  chartValue: {
    fontSize: 11,
    color: '#94a3b8',
  },
  skillContainer: {
    marginBottom: 20,
  },
  skillHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  skillName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
  },
  skillLevel: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  skillLevelText: {
    fontSize: 12,
    color: '#64748b',
    fontWeight: '500',
  },
  skillStars: {
    flexDirection: 'row',
    gap: 2,
  },
  skillProgressBar: {
    height: 8,
    backgroundColor: '#e2e8f0',
    borderRadius: 4,
    overflow: 'hidden',
    marginBottom: 4,
  },
  skillProgressFill: {
    height: '100%',
    borderRadius: 4,
  },
  skillProgressText: {
    fontSize: 12,
    color: '#64748b',
  },
  achievementCard: {
    marginBottom: 12,
  },
  achievementGradient: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
    borderRadius: 16,
    backgroundColor: '#ffffff',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  achievementIcon: {
    width: 48,
    height: 48,
    borderRadius: 12,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 16,
  },
  achievementContent: {
    flex: 1,
  },
  achievementTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: '#1e293b',
    marginBottom: 4,
  },
  achievementDescription: {
    fontSize: 14,
    color: '#64748b',
    lineHeight: 20,
    marginBottom: 4,
  },
  achievementDate: {
    fontSize: 12,
    color: '#94a3b8',
  },
  // Analytics styles
  analyticsCard: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    padding: 16,
    marginTop: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  analyticsRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 16,
  },
  analyticsItem: {
    flex: 1,
    alignItems: 'center',
  },
  analyticsLabel: {
    fontSize: 14,
    color: '#6b7280',
    marginBottom: 4,
  },
  analyticsValue: {
    fontSize: 18,
    fontWeight: '700',
    color: '#1f2937',
    marginBottom: 2,
  },
  analyticsSubtext: {
    fontSize: 12,
    color: '#9ca3af',
  },
  paceTrend: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingTop: 12,
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
  },
  paceTrendLabel: {
    fontSize: 14,
    color: '#6b7280',
    marginRight: 8,
  },
  paceTrendValue: {
    fontSize: 14,
    fontWeight: '600',
  },
  skillCard: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    padding: 16,
    marginTop: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 1,
  },
  skillCardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  skillCardName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1f2937',
  },
  skillCardLevel: {
    fontSize: 14,
    color: '#3b82f6',
    fontWeight: '500',
  },
  skillCardProgress: {
    marginTop: 8,
  },
  skillCardProgressBar: {
    height: 8,
    backgroundColor: '#e5e7eb',
    borderRadius: 4,
    overflow: 'hidden',
    marginBottom: 8,
  },
  skillCardProgressFill: {
    height: '100%',
    backgroundColor: '#3b82f6',
    borderRadius: 4,
  },
  skillStats: {
    fontSize: 12,
    color: '#6b7280',
  },
  timeAnalyticsCard: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    padding: 16,
    marginTop: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  timeAnalyticsRow: {
    flexDirection: 'row',
    justifyContent: 'space-around',
  },
  timeAnalyticsItem: {
    alignItems: 'center',
    flex: 1,
  },
  timeAnalyticsLabel: {
    fontSize: 12,
    color: '#6b7280',
    marginTop: 8,
    marginBottom: 4,
  },
  timeAnalyticsValue: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1f2937',
  },
  recommendationsCard: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    padding: 16,
    marginTop: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 4,
    elevation: 3,
  },
  recommendationText: {
    fontSize: 16,
    color: '#1f2937',
    fontWeight: '500',
    marginBottom: 12,
    lineHeight: 24,
  },
  goalsList: {
    marginTop: 8,
  },
  goalItem: {
    marginBottom: 6,
  },
  goalText: {
    fontSize: 14,
    color: '#4b5563',
    lineHeight: 20,
  },
  // Real-time progress styles
  skillLevelContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  currentVideoSection: {
    paddingHorizontal: 20,
    marginTop: 24,
  },
  currentVideoHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  currentVideoTitleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  currentVideoTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: '#1e293b',
  },
  liveIndicator: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    backgroundColor: '#fee2e2',
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 12,
  },
  liveDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    backgroundColor: '#ef4444',
  },
  liveText: {
    fontSize: 10,
    fontWeight: '700',
    color: '#ef4444',
    letterSpacing: 0.5,
  },
  currentVideoCard: {
    backgroundColor: '#ffffff',
    borderRadius: 16,
    padding: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  currentVideoInfo: {
    marginBottom: 12,
  },
  currentVideoName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 4,
  },
  currentVideoCourse: {
    fontSize: 14,
    color: '#64748b',
  },
  currentVideoProgressContainer: {
    marginTop: 8,
  },
  currentVideoProgressBar: {
    height: 8,
    backgroundColor: '#f1f5f9',
    borderRadius: 4,
    overflow: 'hidden',
    marginBottom: 8,
  },
  currentVideoProgressFill: {
    height: '100%',
    backgroundColor: '#0066CC',
    borderRadius: 4,
  },
  currentVideoProgressInfo: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
  },
  currentVideoProgressText: {
    fontSize: 14,
    fontWeight: '700',
    color: '#0066CC',
  },
  currentVideoTimeText: {
    fontSize: 12,
    color: '#64748b',
  },
  recentVideosSection: {
    paddingHorizontal: 20,
    marginTop: 24,
  },
  videoProgressCard: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    padding: 16,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 1,
  },
  videoProgressHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 12,
  },
  videoProgressInfo: {
    flex: 1,
    marginRight: 12,
  },
  videoProgressTitle: {
    fontSize: 15,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 4,
  },
  videoProgressCourse: {
    fontSize: 13,
    color: '#64748b',
  },
  videoProgressPercentage: {
    fontSize: 16,
    fontWeight: '700',
    color: '#0066CC',
  },
  videoProgressBarContainer: {
    marginBottom: 8,
  },
  videoProgressBar: {
    height: 6,
    backgroundColor: '#f1f5f9',
    borderRadius: 3,
    overflow: 'hidden',
  },
  videoProgressBarFill: {
    height: '100%',
    borderRadius: 3,
  },
  videoProgressTime: {
    fontSize: 11,
    color: '#94a3b8',
  },
  emptyStateCard: {
    backgroundColor: '#ffffff',
    borderRadius: 12,
    padding: 32,
    alignItems: 'center',
    justifyContent: 'center',
    marginTop: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.05,
    shadowRadius: 2,
    elevation: 1,
  },
  emptyStateText: {
    fontSize: 16,
    fontWeight: '600',
    color: '#64748b',
    marginBottom: 8,
  },
  emptyStateSubtext: {
    fontSize: 14,
    color: '#94a3b8',
    textAlign: 'center',
  },
  errorBanner: {
    backgroundColor: '#fee2e2',
    borderRadius: 8,
    padding: 12,
    marginBottom: 16,
    borderLeftWidth: 4,
    borderLeftColor: '#ef4444',
  },
  errorBannerText: {
    fontSize: 14,
    color: '#dc2626',
    fontWeight: '500',
  },
  // Study History styles
  studyHistorySection: {
    paddingHorizontal: 20,
    marginTop: 24,
  },
  studyHistoryHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  studyHistoryTitleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  loadingText: {
    fontSize: 12,
    color: '#64748b',
    fontStyle: 'italic',
  },
  studyHistoryList: {
    backgroundColor: '#ffffff',
    borderRadius: 16,
    padding: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  studyHistoryItem: {
    flexDirection: 'row',
    marginBottom: 20,
  },
  studyHistoryTimeline: {
    alignItems: 'center',
    marginRight: 16,
    width: 24,
  },
  studyHistoryDot: {
    width: 12,
    height: 12,
    borderRadius: 6,
    borderWidth: 2,
    borderColor: '#ffffff',
    zIndex: 1,
  },
  studyHistoryLine: {
    flex: 1,
    width: 2,
    backgroundColor: '#e2e8f0',
    marginTop: 4,
    marginBottom: -4,
  },
  studyHistoryContent: {
    flex: 1,
    paddingBottom: 4,
  },
  studyHistoryContentHeader: {
    flexDirection: 'row',
    alignItems: 'flex-start',
    marginBottom: 4,
  },
  studyHistoryIconContainer: {
    width: 32,
    height: 32,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 12,
  },
  studyHistoryInfo: {
    flex: 1,
    marginRight: 12,
  },
  studyHistoryCourse: {
    fontSize: 15,
    fontWeight: '600',
    color: '#1e293b',
    marginBottom: 2,
  },
  studyHistoryLesson: {
    fontSize: 13,
    color: '#64748b',
  },
  studyHistoryMeta: {
    alignItems: 'flex-end',
  },
  studyHistoryDuration: {
    fontSize: 15,
    fontWeight: '700',
    color: '#0066CC',
    marginBottom: 2,
  },
  studyHistoryTime: {
    fontSize: 11,
    color: '#94a3b8',
  },
  studyHistoryBadge: {
    alignSelf: 'flex-start',
    backgroundColor: '#f1f5f9',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
    marginTop: 8,
  },
  studyHistoryBadgeText: {
    fontSize: 11,
    fontWeight: '600',
    textTransform: 'capitalize',
  },
});