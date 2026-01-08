import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Dimensions, Modal, Image } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { Code, Target, Clock, TrendingUp, Award, BookOpen, Zap, Terminal, GraduationCap, Bug, GitBranch } from 'lucide-react-native';
import { apiFetch } from '../utils/api';
import { useRouter } from 'expo-router';
import { useTheme } from '../../hooks/useTheme';
import { useResponsive } from '../../hooks/useResponsive';
import { useFadeIn, useSlideIn, useScaleIn } from '../../hooks/useAnimations';
import { useAuth } from '../../hooks/useAuth';
import AnimatedCard from '../../components/AnimatedCard';
import AnimatedButton from '../../components/AnimatedButton';
import ConnectionError from '../../components/ConnectionError';
import { responsiveStyles, COLORS, getResponsiveValue, getResponsiveFontSize } from '../../styles/responsive';

const { width } = Dimensions.get('window');

interface LearningCard {
  id: string;
  title: string;
  progress: number;
  difficulty: 'Beginner' | 'Intermediate' | 'Advanced';
  category: string;
  icon: React.ComponentType<any>;
  color: string;
  thumbnail?: any; // ImageSourcePropType
  videoId?: string;
  courseId?: string;
  recommendationScore?: number;
  recommendationReason?: string;
}

interface Achievement {
  id: string;
  title: string;
  description: string;
  unlocked: boolean;
  icon: React.ComponentType<any>;
}

export default function Dashboard() {
  const { colors } = useTheme();
  const { isPhone, isSmallScreen } = useResponsive();
  const { user, isLoading } = useAuth();
  const router = useRouter();
  const [userName, setUserName] = useState('Alex');

  // Animations
  const fadeAnim = useFadeIn(300);
  const slideAnim = useSlideIn('up', 400);
  const scaleAnim = useScaleIn(300, 200);
  const [currentStreak, setCurrentStreak] = useState(0);
  const [totalPoints, setTotalPoints] = useState(0);
  const [weeklyGoal, setWeeklyGoal] = useState(0);
  const [serverUser, setServerUser] = useState<string | null>(null);
  const [dashError, setDashError] = useState<string | null>(null);
  const [reportOpen, setReportOpen] = useState(false);
  const [reportLoading, setReportLoading] = useState(false);
  const [reportData, setReportData] = useState<any>(null);
  const [reportError, setReportError] = useState<string | null>(null);

  useEffect(() => {
    console.log('🏠 Home screen - user:', user, 'isLoading:', isLoading);
    if (user) {
      // Prioritize username, then full_name, then email
      const displayName = user.username || user.full_name || user.email || 'User';
      console.log('👤 Setting display name to:', displayName);
      setUserName(displayName);
      setServerUser(displayName);
    } else if (!isLoading) {
      // User not authenticated, use default name
      console.log('❌ No user data, using default name "Alex"');
      setUserName('Alex');
      setServerUser(null);
    }
  }, [user, isLoading]);

  const fallbackRecommendedCourses: LearningCard[] = [
    {
      id: '1',
      title: 'JavaScript Fundamentals',
      progress: 65,
      difficulty: 'Intermediate',
      category: 'Programming',
      icon: Code,
      color: '#1e3a8a',
      thumbnail: require('../../assets/images/favicon.png'),
      videoId: 'CBYHwZcbD-s',
      courseId: 'course-js'
    },
    {
      id: '2',
      title: 'React Native Basics',
      progress: 30,
      difficulty: 'Beginner',
      category: 'Mobile Development',
      icon: Terminal,
      color: '#00A896',
      thumbnail: require('../../assets/images/favicon.png'),
      videoId: 'dQw4w9WgXcQ',
      courseId: 'course-rn'
    },
    {
      id: '3',
      title: 'Advanced Algorithms',
      progress: 0,
      difficulty: 'Advanced',
      category: 'Computer Science',
      icon: Target,
      color: '#FF6B35',
      thumbnail: require('../../assets/images/favicon.png'),
      videoId: '9bZkp7q19f0',
      courseId: 'course-algo'
    }
  ];

  const [recommendedCourses, setRecommendedCourses] = useState<LearningCard[]>(fallbackRecommendedCourses);
  const [dashboardData, setDashboardData] = useState<{
    recommendations?: any[];
    courses?: any[];
    user?: any;
    algorithm_info?: any;
    learning_path?: any;
  } | null>(null);

  const getThumbnailSource = (videoId?: string, provided?: string | undefined) => {
    if (provided) return { uri: provided };
    if (videoId) return { uri: `https://img.youtube.com/vi/${videoId}/hqdefault.jpg` };
    return require('../../assets/images/favicon.png');
  };

  const inferVideoId = (title?: string, category?: string): string | undefined => {
    const t = (title || '').toLowerCase();
    const c = (category || '').toLowerCase();
    if (t.includes('react native') || c.includes('react native')) return 'bMknfKXIFA8'; // RN basics
    if (t.includes('react') || c.includes('react')) return 'Ke90Tje7VS0'; // React intro
    if (t.includes('javascript') || t.includes('js') || c.includes('javascript')) return 'upDLs1sn7g4'; // JS fundamentals
    if (t.includes('algorithm') || c.includes('computer')) return '8hly31xKli0'; // Algorithms intro
    if (t.includes('python') || c.includes('python')) return 'rfscVS0vtbw'; // Python full course
    return undefined;
  };

  useEffect(() => {
    (async () => {
      try {
        const dash = await apiFetch('/api/v1/home/dashboard') as {
          recommendations?: any[];
          courses?: any[];
          user?: any;
          statistics?: any;
          algorithm_info?: any;
          learning_path?: any;
        } | null;
        setDashboardData(dash);

        // Set serverUser from dashboard response (prioritize username)
        if (dash?.user) {
          const displayName = dash.user.username || dash.user.full_name || dash.user.email || null;
          if (displayName) {
            setServerUser(displayName);
            setUserName(displayName);
          }
        }

        // Extract real statistics from dashboard
        if (dash?.statistics) {
          setCurrentStreak(dash.statistics.current_streak || 0);
          setWeeklyGoal(Math.round(dash.statistics.goal_progress || 0));
        }

        // Calculate total points from user data
        if (dash?.user) {
          const points = (dash.user.total_study_time || 0) * 10; // 10 points per minute
          setTotalPoints(points);
        }

        // Get recommendations from dashboard (uses hybrid algorithm)
        const recs = (dash && (dash.recommendations || dash.courses)) as any[] | undefined;
        if (Array.isArray(recs) && recs.length > 0) {
          const mapped: LearningCard[] = recs.map((r, idx) => ({
            id: String(r.id ?? idx),
            title: r.title ?? r.name ?? 'Course',
            progress: Number(r.progress ?? 0),
            difficulty: (r.difficulty_level ?? r.difficulty ?? 'Beginner') as LearningCard['difficulty'],
            category: r.category ?? 'General',
            icon: Code,
            color: '#1e3a8a',
            videoId: (r.video_id || r.videoId) ?? inferVideoId(r.title ?? r.name, r.category),
            courseId: r.course_id || r.courseId || r.id || `course-${(r.title ?? r.name ?? 'course').toString().toLowerCase().replace(/[^a-z0-9]+/g, '-')}`,
            thumbnail: getThumbnailSource((r.video_id || r.videoId) ?? inferVideoId(r.title ?? r.name, r.category), r.thumbnail_url)?.uri
              ? { uri: getThumbnailSource(r.video_id || r.videoId, r.thumbnail_url).uri as string }
              : require('../../assets/images/favicon.png'),
            recommendationScore: r.recommendation_score ?? r.hybrid_score,
            recommendationReason: r.recommendation_reason ?? r.reason,
          }));
          setRecommendedCourses(mapped);
        } else {
          setRecommendedCourses(fallbackRecommendedCourses);
        }
      } catch (e) {
        console.error('Error loading dashboard:', e);
        setRecommendedCourses(fallbackRecommendedCourses);
      }
    })();
  }, []);

  const [recentAchievements, setRecentAchievements] = useState<Achievement[]>([]);

  // Fetch achievements from API
  useEffect(() => {
    (async () => {
      try {
        const achievementsData = await apiFetch<{ achievements?: any[] }>('/progress/achievements');
        if (achievementsData?.achievements && Array.isArray(achievementsData.achievements)) {
          const mapped: Achievement[] = achievementsData.achievements.map((ach: any) => ({
            id: ach.id || String(Date.now()),
            title: ach.title || 'Achievement',
            description: ach.description || '',
            unlocked: !!ach.earned_at,
            icon: Code, // Default icon, can be enhanced with icon mapping
          }));
          setRecentAchievements(mapped);
        } else {
          setRecentAchievements([]);
        }
      } catch (e) {
        console.error('Error loading achievements:', e);
        setRecentAchievements([]);
      }
    })();
  }, []);

  const dynamicStyles = createStyles(colors);

  const openDetailedReport = async () => {
    try {
      setReportOpen(true);
      setReportLoading(true);
      setReportError(null);
      const userId = (user as any)?.id || 'anonymous';
      const data = await apiFetch<any>(`/api/v1/analytics/user/${encodeURIComponent(userId)}`);
      setReportData(data);
    } catch (e: any) {
      setReportError('Failed to load report');
    } finally {
      setReportLoading(false);
    }
  };

  const renderCourseCard = (course: LearningCard) => (
    <TouchableOpacity
      key={course.id}
      style={dynamicStyles.courseCard}
      onPress={() => router.push({ pathname: '/(tabs)/video-player', params: { video_id: course.videoId || '', course_id: course.courseId || '' } })}
    >
      {(
        <View style={dynamicStyles.courseThumbWrapper}>
          <Image source={getThumbnailSource(course.videoId, (course.thumbnail as any)?.uri)?.uri ? { uri: getThumbnailSource(course.videoId, (course.thumbnail as any)?.uri).uri as string } : (course.thumbnail || require('../../assets/images/favicon.png'))} style={dynamicStyles.courseThumb} resizeMode="cover" />
        </View>
      )}
      <LinearGradient
        colors={[course.color + '15', course.color + '05']}
        style={dynamicStyles.courseCardGradient}
      >
        <View style={dynamicStyles.courseCardHeader}>
          <View style={[dynamicStyles.courseIcon, { backgroundColor: course.color + '20' }]}>
            <course.icon size={20} color={course.color} />
          </View>
          <Text style={[dynamicStyles.difficultyBadge, { backgroundColor: course.color + '15', color: course.color }]}>
            {course.difficulty}
          </Text>
        </View>
        <Text style={dynamicStyles.courseTitle}>{course.title}</Text>
        <Text style={dynamicStyles.courseCategory}>{course.category}</Text>

        {/* Recommendation Score & Reason */}
        {course.recommendationScore !== undefined && course.recommendationScore > 0 && (
          <View style={{ marginTop: 8, marginBottom: 4 }}>
            <View style={{ flexDirection: 'row', alignItems: 'center', gap: 6 }}>
              <View style={{
                backgroundColor: '#10b98120',
                paddingHorizontal: 6,
                paddingVertical: 2,
                borderRadius: 8,
                flexDirection: 'row',
                alignItems: 'center',
                gap: 4
              }}>
                <Text style={{ fontSize: 10, color: '#10b981', fontWeight: '600' }}>
                  ⭐ {Math.round(course.recommendationScore * 100)}% Match
                </Text>
              </View>
            </View>
            {course.recommendationReason && (
              <Text style={{
                fontSize: 11,
                color: colors.text + 'AA',
                marginTop: 4,
                fontStyle: 'italic',
                lineHeight: 14
              }} numberOfLines={2}>
                {course.recommendationReason}
              </Text>
            )}
          </View>
        )}

        <View style={dynamicStyles.progressContainer}>
          <View style={dynamicStyles.progressBar}>
            <View
              style={[dynamicStyles.progressFill, { width: `${course.progress}%`, backgroundColor: course.color }]}
            />
          </View>
          <Text style={dynamicStyles.progressText}>{course.progress}%</Text>
        </View>
      </LinearGradient>
    </TouchableOpacity>
  );

  const renderAchievementBadge = (achievement: Achievement) => (
    <View key={achievement.id} style={[dynamicStyles.achievementBadge, !achievement.unlocked && dynamicStyles.achievementLocked]}>
      <View style={[dynamicStyles.achievementIcon, { backgroundColor: achievement.unlocked ? colors.primary + '15' : colors.textMuted + '15' }]}>
        <achievement.icon
          size={16}
          color={achievement.unlocked ? colors.primary : colors.textMuted}
        />
      </View>
      <Text style={[dynamicStyles.achievementTitle, !achievement.unlocked && dynamicStyles.achievementTitleLocked]}>
        {achievement.title}
      </Text>
    </View>
  );

  return (
    <ScrollView style={dynamicStyles.container} showsVerticalScrollIndicator={false}>
      {/* Connection Error Banner */}
      <ConnectionError
        error={dashError || ''}
        onRetry={() => {
          setDashError(null);
          // Retry API call
          apiFetch('/api/v1/home/dashboard').then((dash: any) => {
            const displayName = dash?.user?.username || dash?.user?.full_name || dash?.user?.email || null;
            if (displayName) {
              setServerUser(displayName);
              setUserName(displayName);
            }
            setDashError(null);
          }).catch((e) => {
            setDashError(e?.message || 'Failed to load dashboard data');
          });
        }}
        isVisible={!!dashError}
      />

      {/* Header */}
      <LinearGradient
        colors={[colors.primary, colors.primaryDark]}
        style={dynamicStyles.header}
      >
        <Text style={dynamicStyles.greeting}>Good morning, {serverUser || userName}! 👋</Text>
        <Text style={dynamicStyles.subtitle}>
          Ready to master coding and build amazing apps? 💻✨
        </Text>

        <View style={dynamicStyles.statsContainer}>
          <View style={dynamicStyles.statCard}>
            <Zap size={20} color="#ffffff" />
            <Text style={dynamicStyles.statValue}>{currentStreak}</Text>
            <Text style={dynamicStyles.statLabel}>Day Streak</Text>
          </View>
          <View style={dynamicStyles.statCard}>
            <Award size={20} color="#ffffff" />
            <Text style={dynamicStyles.statValue}>{totalPoints.toLocaleString()}</Text>
            <Text style={dynamicStyles.statLabel}>Total Points</Text>
          </View>
          <View style={dynamicStyles.statCard}>
            <TrendingUp size={20} color="#ffffff" />
            <Text style={dynamicStyles.statValue}>{weeklyGoal}%</Text>
            <Text style={dynamicStyles.statLabel}>Weekly Goal</Text>
          </View>
        </View>
      </LinearGradient>

      {/* Quick Actions */}
      <View style={dynamicStyles.section}>
        <Text style={dynamicStyles.sectionTitle}>⚡ Quick Actions</Text>
        <View style={dynamicStyles.quickActions}>
          <TouchableOpacity style={dynamicStyles.quickActionButton} onPress={() => router.push('/(tabs)/tutor')}>
            <Code size={24} color={colors.primary} />
            <Text style={dynamicStyles.quickActionText}>💻 Continue Coding</Text>
          </TouchableOpacity>
          <TouchableOpacity style={dynamicStyles.quickActionButton} onPress={() => router.push('/(tabs)/programming-qa')}>
            <Terminal size={24} color={colors.accentLight} />
            <Text style={dynamicStyles.quickActionText}>🔧 Practice Challenges</Text>
          </TouchableOpacity>
        </View>
      </View>

      {/* AI Recommendations */}
      <View style={dynamicStyles.section}>
        <View style={{ flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
          <Text style={dynamicStyles.sectionTitle}>🤖 AI Recommended for You</Text>
          {dashboardData?.algorithm_info?.hybrid_algorithm_used && (
            <View style={{
              backgroundColor: '#10b98120',
              paddingHorizontal: 8,
              paddingVertical: 4,
              borderRadius: 12,
              flexDirection: 'row',
              alignItems: 'center',
              gap: 4
            }}>
              <Text style={{ fontSize: 10, color: '#10b981', fontWeight: '600' }}>✨ Hybrid AI</Text>
            </View>
          )}
        </View>
        {dashboardData?.learning_path?.reasoning && (
          <Text style={{
            fontSize: 12,
            color: colors.text + 'AA',
            marginBottom: 8,
            paddingHorizontal: 4,
            fontStyle: 'italic'
          }}>
            {dashboardData.learning_path.reasoning}
          </Text>
        )}
        <ScrollView horizontal showsHorizontalScrollIndicator={false} style={dynamicStyles.coursesScrollView}>
          {recommendedCourses.map(renderCourseCard)}
        </ScrollView>
        {dashboardData?.recommendations && dashboardData.recommendations.length > 0 && (
          <View style={{ marginTop: 8, paddingHorizontal: 4 }}>
            <Text style={{ fontSize: 10, color: colors.text + '80' }}>
              💡 Recommendations powered by Content Filtering + Decision Tree algorithms
            </Text>
          </View>
        )}
      </View>

      {/* Recent Achievements */}
      <View style={dynamicStyles.section}>
        <Text style={dynamicStyles.sectionTitle}>🏆 Recent Achievements</Text>
        <ScrollView horizontal showsHorizontalScrollIndicator={false}>
          {recentAchievements.map(renderAchievementBadge)}
        </ScrollView>
      </View>

      {/* Learning Insights */}
      <View style={dynamicStyles.section}>
        <TouchableOpacity style={dynamicStyles.insightCard} onPress={openDetailedReport}>
          <LinearGradient
            colors={[colors.accentLight + '15', colors.accentLight + '05']}
            style={dynamicStyles.insightGradient}
          >
            <View style={dynamicStyles.insightHeader}>
              <Clock size={20} color={colors.accentLight} />
              <Text style={dynamicStyles.insightTitle}>📊 Weekly Learning Report</Text>
            </View>
            <Text style={dynamicStyles.insightText}>
              You've spent 4.5 hours coding this week. Great progress! 🎉 Consider tackling the JavaScript Fundamentals module next.
            </Text>
            <Text style={dynamicStyles.insightAction}>View detailed report →</Text>
          </LinearGradient>
        </TouchableOpacity>
      </View>

      {/* Detailed Report Modal */}
      <Modal visible={reportOpen} transparent animationType="fade" onRequestClose={() => setReportOpen(false)}>
        <View style={dynamicStyles.reportModalBackdrop}>
          <View style={dynamicStyles.reportModal}>
            <Text style={dynamicStyles.reportTitle}>Weekly Learning Report</Text>
            {reportLoading ? (
              <Text style={dynamicStyles.reportText}>Loading…</Text>
            ) : reportError ? (
              <Text style={dynamicStyles.reportError}>{reportError}</Text>
            ) : (
              <ScrollView style={dynamicStyles.reportScroll}>
                <Text style={dynamicStyles.reportText}>{reportData ? JSON.stringify(reportData, null, 2) : 'No data'}</Text>
              </ScrollView>
            )}
            <TouchableOpacity style={dynamicStyles.reportClose} onPress={() => setReportOpen(false)}>
              <Text style={dynamicStyles.reportCloseText}>Close</Text>
            </TouchableOpacity>
          </View>
        </View>
      </Modal>
    </ScrollView>
  );
}

const createStyles = (colors: any) => StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.background,
  },
  header: {
    paddingTop: getResponsiveValue(50, 60, 70),
    paddingBottom: getResponsiveValue(24, 30, 36),
    paddingHorizontal: getResponsiveValue(16, 20, 24),
  },
  greeting: {
    fontSize: getResponsiveFontSize(20, 24, 28),
    fontWeight: '700',
    color: '#ffffff',
    marginBottom: 4,
  },
  subtitle: {
    fontSize: getResponsiveFontSize(14, 16, 18),
    color: '#e2e8f0',
    marginBottom: getResponsiveValue(20, 24, 28),
  },
  statsContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
  },
  statCard: {
    alignItems: 'center',
    flex: 1,
  },
  statValue: {
    fontSize: 20,
    fontWeight: '700',
    color: '#ffffff',
    marginTop: 8,
  },
  statLabel: {
    fontSize: 12,
    color: '#cbd5e1',
    marginTop: 2,
  },
  section: {
    paddingHorizontal: 20,
    marginTop: 24,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: colors.text,
    marginBottom: 16,
  },
  quickActions: {
    flexDirection: 'row',
    gap: 12,
  },
  quickActionButton: {
    flex: 1,
    backgroundColor: colors.surface,
    paddingVertical: 16,
    paddingHorizontal: 20,
    borderRadius: 12,
    alignItems: 'center',
    shadowColor: colors.shadow,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 3,
    elevation: 2,
  },
  quickActionText: {
    fontSize: 14,
    fontWeight: '600',
    color: colors.primary,
    marginTop: 8,
  },
  coursesScrollView: {
    marginLeft: -20,
    paddingLeft: 20,
  },
  courseCard: {
    width: width * 0.72,
    marginRight: 16,
  },
  courseThumbWrapper: {
    width: '100%',
    height: Math.max(120, Math.round(width * 0.72 * 9 / 16)),
    borderTopLeftRadius: 16,
    borderTopRightRadius: 16,
    overflow: 'hidden',
    backgroundColor: '#0f172a',
  },
  courseThumb: {
    width: '100%',
    height: '100%',
  },
  courseCardGradient: {
    padding: 20,
    borderRadius: 16,
    backgroundColor: colors.surface,
    shadowColor: colors.shadow,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  courseCardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  courseIcon: {
    width: 36,
    height: 36,
    borderRadius: 8,
    alignItems: 'center',
    justifyContent: 'center',
  },
  difficultyBadge: {
    fontSize: 11,
    fontWeight: '600',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 6,
  },
  courseTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: colors.text,
    marginBottom: 4,
  },
  courseCategory: {
    fontSize: 14,
    color: colors.textSecondary,
    marginBottom: 16,
  },
  progressContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  progressBar: {
    flex: 1,
    height: 6,
    backgroundColor: colors.border,
    borderRadius: 3,
  },
  progressFill: {
    height: '100%',
    borderRadius: 3,
  },
  progressText: {
    fontSize: 12,
    fontWeight: '600',
    color: colors.textSecondary,
  },
  achievementBadge: {
    alignItems: 'center',
    marginRight: 16,
    width: 80,
  },
  achievementLocked: {
    opacity: 0.5,
  },
  achievementIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    alignItems: 'center',
    justifyContent: 'center',
    marginBottom: 8,
  },
  achievementTitle: {
    fontSize: 12,
    fontWeight: '600',
    color: colors.text,
    textAlign: 'center',
  },
  achievementTitleLocked: {
    color: colors.textMuted,
  },
  insightCard: {
    marginBottom: 20,
  },
  insightGradient: {
    padding: 20,
    borderRadius: 16,
    backgroundColor: colors.surface,
    shadowColor: colors.shadow,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  insightHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  insightTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: colors.text,
    marginLeft: 8,
  },
  insightText: {
    fontSize: 14,
    color: colors.textSecondary,
    lineHeight: 20,
    marginBottom: 12,
  },
  insightAction: {
    fontSize: 14,
    fontWeight: '600',
    color: colors.accentLight,
  },
  reportModalBackdrop: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.6)',
    alignItems: 'center',
    justifyContent: 'center',
    padding: 20,
  },
  reportModal: {
    width: '100%',
    maxWidth: 800,
    backgroundColor: colors.surface,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: colors.border,
    padding: 16,
  },
  reportTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: colors.text,
    marginBottom: 8,
  },
  reportScroll: {
    maxHeight: 400,
    marginBottom: 12,
  },
  reportText: {
    color: colors.text,
    fontSize: 13,
    lineHeight: 18,
    fontFamily: 'monospace',
  },
  reportError: {
    color: '#ff6b6b',
    fontSize: 14,
    marginVertical: 8,
  },
  reportClose: {
    alignSelf: 'flex-end',
    paddingHorizontal: 12,
    paddingVertical: 8,
    backgroundColor: colors.primary,
    borderRadius: 8,
  },
  reportCloseText: {
    color: '#fff',
    fontWeight: '600',
  },
});