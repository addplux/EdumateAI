import React, { useEffect, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, Switch, Modal, Alert } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { User, Settings, Bell, Shield, BookOpen, Award, Moon, Sun, ChevronRight, LogOut, CreditCard as Edit, Camera, X, Lock, Key, Eye, Smartphone } from 'lucide-react-native';
import { apiFetch } from '../utils/api';
import { getAuthToken, setAuthToken } from '../utils/auth';
import { useTheme } from '../../hooks/useTheme';
import { useAuth } from '../../hooks/useAuth';

interface ProfileSetting {
  id: string;
  title: string;
  subtitle?: string;
  icon: React.ComponentType<any>;
  type: 'navigation' | 'toggle' | 'action';
  value?: boolean;
  onPress?: () => void;
  onToggle?: (value: boolean) => void;
  color: string;
}

export default function Profile() {
  const { isDarkMode, colors, toggleTheme } = useTheme();
  const { isAuthenticated, signOut } = useAuth();
  const [notifications, setNotifications] = useState(true);
  const [autoPlay, setAutoPlay] = useState(false);
  const [userName, setUserName] = useState<string>('👤 Alex Johnson');
  const [userEmail, setUserEmail] = useState<string>('📧 alex.johnson@email.com');

  // Modal states
  const [securityModalVisible, setSecurityModalVisible] = useState(false);
  const [achievementsModalVisible, setAchievementsModalVisible] = useState(false);
  const [settingsModalVisible, setSettingsModalVisible] = useState(false);


  useEffect(() => {
    const token = getAuthToken();
    if (!token || !isAuthenticated) {
      // Reset to defaults when not authenticated
      setUserName('👤 Alex Johnson');
      setUserEmail('📧 alex.johnson@email.com');
      return;
    }

    apiFetch<any>('/auth/me')
      .then((u) => {
        const name = u?.username || u?.name || u?.full_name || u?.email?.split('@')?.[0] || 'User';
        const email = u?.email || 'alex.johnson@email.com';
        setUserName(`👤 ${name}`);
        setUserEmail(`📧 ${email}`);
      })
      .catch((error) => {
        console.log('Failed to fetch user profile:', error);
        // keep defaults on error
      });
  }, [isAuthenticated]);

  // Helper function to determine level
  const determineLevel = (totalMinutes: number): string => {
    if (totalMinutes < 300) return 'Beginner';
    if (totalMinutes < 1200) return 'Intermediate';
    return 'Advanced';
  };

  // Fetch user statistics
  useEffect(() => {
    const token = getAuthToken();
    if (!token || !isAuthenticated) {
      // Reset to defaults when not authenticated
      setUserStats({
        coursesCompleted: 0,
        totalHours: 0,
        streak: 0,
        achievements: 0,
        level: 'Beginner',
        points: 0
      });
      return;
    }

    // Fetch user statistics
    apiFetch<any>('/api/v1/home/stats')
      .then((stats) => {
        setUserStats({
          coursesCompleted: stats?.completed_courses || 0,
          totalHours: Math.round((stats?.total_study_time || 0) / 60 * 10) / 10, // Convert minutes to hours
          streak: stats?.current_streak || 0,
          achievements: stats?.favorite_categories?.length || 0,
          level: determineLevel(stats?.total_study_time || 0),
          points: (stats?.total_study_time || 0) * 10 // 10 points per minute
        });
      })
      .catch((error) => {
        console.log('Failed to fetch user stats:', error);
        // Keep defaults on error
      });
  }, [isAuthenticated]);

  const [userStats, setUserStats] = useState({
    coursesCompleted: 0,
    totalHours: 0,
    streak: 0,
    achievements: 0,
    level: 'Beginner',
    points: 0
  });

  const profileSettings: ProfileSetting[] = [
    {
      id: 'notifications',
      title: '🔔 Push Notifications',
      subtitle: 'Get notified about new courses and progress 📱',
      icon: Bell,
      type: 'toggle',
      value: notifications,
      onToggle: setNotifications,
      color: '#1e3a8a'
    },
    {
      id: 'darkMode',
      title: '🌙 Dark Mode',
      subtitle: 'Switch to dark theme 🌚',
      icon: isDarkMode ? Moon : Sun,
      type: 'toggle',
      value: isDarkMode,
      onToggle: toggleTheme,
      color: '#8B5CF6'
    },
    {
      id: 'autoPlay',
      title: '▶️ Auto-play Videos',
      subtitle: 'Automatically play next lesson video 🎬',
      icon: BookOpen,
      type: 'toggle',
      value: autoPlay,
      onToggle: setAutoPlay,
      color: '#00A896'
    }
  ];

  const menuItems: ProfileSetting[] = [
    {
      id: 'security',
      title: '🔐 Security & Privacy',
      subtitle: 'Manage your account security 🛡️',
      icon: Shield,
      type: 'navigation',
      onPress: () => setSecurityModalVisible(true),
      color: '#1e3a8a'
    },
    {
      id: 'achievements',
      title: '🏆 Achievements',
      subtitle: 'View all your earned badges 🎖️',
      icon: Award,
      type: 'navigation',
      onPress: () => setAchievementsModalVisible(true),
      color: '#FF6B35'
    },
    {
      id: 'settings',
      title: '⚙️ App Settings',
      subtitle: 'Customize your learning experience 🎨',
      icon: Settings,
      type: 'navigation',
      onPress: () => setSettingsModalVisible(true),
      color: '#64748b'
    }
  ];

  const renderSettingItem = (setting: ProfileSetting) => (
    <TouchableOpacity
      key={setting.id}
      style={dynamicStyles.settingItem}
      onPress={setting.onPress}
      disabled={setting.type === 'toggle'}
    >
      <View style={[dynamicStyles.settingIcon, { backgroundColor: setting.color + '15' }]}>
        <setting.icon size={20} color={setting.color} />
      </View>

      <View style={dynamicStyles.settingContent}>
        <Text style={dynamicStyles.settingTitle}>{setting.title}</Text>
        {setting.subtitle && (
          <Text style={dynamicStyles.settingSubtitle}>{setting.subtitle}</Text>
        )}
      </View>

      {setting.type === 'toggle' && setting.onToggle && (
        <Switch
          value={setting.value}
          onValueChange={setting.onToggle}
          trackColor={{ false: colors.border, true: setting.color + '40' }}
          thumbColor={setting.value ? setting.color : colors.surface}
        />
      )}

      {setting.type === 'navigation' && (
        <ChevronRight size={20} color={colors.textMuted} />
      )}
    </TouchableOpacity>
  );

  const dynamicStyles = createStyles(colors);

  // Security Modal Content
  const SecurityModal = () => (
    <Modal
      animationType="slide"
      transparent={true}
      visible={securityModalVisible}
      onRequestClose={() => setSecurityModalVisible(false)}
    >
      <View style={dynamicStyles.modalOverlay}>
        <View style={dynamicStyles.modalContent}>
          <View style={dynamicStyles.modalHeader}>
            <Text style={dynamicStyles.modalTitle}>🔐 Security & Privacy</Text>
            <TouchableOpacity onPress={() => setSecurityModalVisible(false)}>
              <X size={24} color={colors.text} />
            </TouchableOpacity>
          </View>

          <ScrollView style={dynamicStyles.modalBody}>
            <TouchableOpacity style={dynamicStyles.securityItem}>
              <Lock size={20} color={colors.primary} />
              <View style={dynamicStyles.securityItemContent}>
                <Text style={dynamicStyles.securityItemTitle}>Change Password</Text>
                <Text style={dynamicStyles.securityItemSubtitle}>Update your account password</Text>
              </View>
              <ChevronRight size={16} color={colors.textMuted} />
            </TouchableOpacity>

            <TouchableOpacity style={dynamicStyles.securityItem}>
              <Key size={20} color={colors.primary} />
              <View style={dynamicStyles.securityItemContent}>
                <Text style={dynamicStyles.securityItemTitle}>Two-Factor Authentication</Text>
                <Text style={dynamicStyles.securityItemSubtitle}>Add extra security to your account</Text>
              </View>
              <ChevronRight size={16} color={colors.textMuted} />
            </TouchableOpacity>

            <TouchableOpacity style={dynamicStyles.securityItem}>
              <Eye size={20} color={colors.primary} />
              <View style={dynamicStyles.securityItemContent}>
                <Text style={dynamicStyles.securityItemTitle}>Privacy Settings</Text>
                <Text style={dynamicStyles.securityItemSubtitle}>Control your data and privacy</Text>
              </View>
              <ChevronRight size={16} color={colors.textMuted} />
            </TouchableOpacity>

            <TouchableOpacity style={dynamicStyles.securityItem}>
              <Smartphone size={20} color={colors.primary} />
              <View style={dynamicStyles.securityItemContent}>
                <Text style={dynamicStyles.securityItemTitle}>Trusted Devices</Text>
                <Text style={dynamicStyles.securityItemSubtitle}>Manage devices with access</Text>
              </View>
              <ChevronRight size={16} color={colors.textMuted} />
            </TouchableOpacity>
          </ScrollView>
        </View>
      </View>
    </Modal>
  );

  // Achievements Modal Content
  const AchievementsModal = () => (
    <Modal
      animationType="slide"
      transparent={true}
      visible={achievementsModalVisible}
      onRequestClose={() => setAchievementsModalVisible(false)}
    >
      <View style={dynamicStyles.modalOverlay}>
        <View style={dynamicStyles.modalContent}>
          <View style={dynamicStyles.modalHeader}>
            <Text style={dynamicStyles.modalTitle}>🏆 Your Achievements</Text>
            <TouchableOpacity onPress={() => setAchievementsModalVisible(false)}>
              <X size={24} color={colors.text} />
            </TouchableOpacity>
          </View>

          <ScrollView style={dynamicStyles.modalBody}>
            <View style={dynamicStyles.achievementItem}>
              <View style={[dynamicStyles.achievementIcon, { backgroundColor: colors.success + '20' }]}>
                <BookOpen size={24} color={colors.success} />
              </View>
              <View style={dynamicStyles.achievementContent}>
                <Text style={dynamicStyles.achievementTitle}>Math Explorer 🔓</Text>
                <Text style={dynamicStyles.achievementDescription}>Completed first algebra module</Text>
                <Text style={dynamicStyles.achievementDate}>Earned 3 days ago</Text>
              </View>
            </View>

            <View style={dynamicStyles.achievementItem}>
              <View style={[dynamicStyles.achievementIcon, { backgroundColor: colors.primary + '20' }]}>
                <Award size={24} color={colors.primary} />
              </View>
              <View style={dynamicStyles.achievementContent}>
                <Text style={dynamicStyles.achievementTitle}>Knowledge Seeker 🔓</Text>
                <Text style={dynamicStyles.achievementDescription}>Achieved 10-day learning streak</Text>
                <Text style={dynamicStyles.achievementDate}>Earned 1 week ago</Text>
              </View>
            </View>

            <View style={[dynamicStyles.achievementItem, { opacity: 0.5 }]}>
              <View style={[dynamicStyles.achievementIcon, { backgroundColor: colors.textMuted + '20' }]}>
                <Award size={24} color={colors.textMuted} />
              </View>
              <View style={dynamicStyles.achievementContent}>
                <Text style={dynamicStyles.achievementTitle}>Quiz Master 🔒</Text>
                <Text style={dynamicStyles.achievementDescription}>Score 90% on 5 consecutive quizzes</Text>
                <Text style={dynamicStyles.achievementDate}>Progress: 3/5 quizzes</Text>
              </View>
            </View>

            <View style={[dynamicStyles.achievementItem, { opacity: 0.5 }]}>
              <View style={[dynamicStyles.achievementIcon, { backgroundColor: colors.textMuted + '20' }]}>
                <User size={24} color={colors.textMuted} />
              </View>
              <View style={dynamicStyles.achievementContent}>
                <Text style={dynamicStyles.achievementTitle}>Study Buddy 🔒</Text>
                <Text style={dynamicStyles.achievementDescription}>Complete 5 group study sessions</Text>
                <Text style={dynamicStyles.achievementDate}>Progress: 0/5 sessions</Text>
              </View>
            </View>
          </ScrollView>
        </View>
      </View>
    </Modal>
  );

  // Settings Modal Content
  const SettingsModal = () => (
    <Modal
      animationType="slide"
      transparent={true}
      visible={settingsModalVisible}
      onRequestClose={() => setSettingsModalVisible(false)}
    >
      <View style={dynamicStyles.modalOverlay}>
        <View style={dynamicStyles.modalContent}>
          <View style={dynamicStyles.modalHeader}>
            <Text style={dynamicStyles.modalTitle}>⚙️ App Settings</Text>
            <TouchableOpacity onPress={() => setSettingsModalVisible(false)}>
              <X size={24} color={colors.text} />
            </TouchableOpacity>
          </View>

          <ScrollView style={dynamicStyles.modalBody}>
            <View style={dynamicStyles.settingSection}>
              <Text style={dynamicStyles.settingSectionTitle}>📚 Learning Preferences</Text>

              <TouchableOpacity style={dynamicStyles.settingOption} onPress={() => Alert.alert('Study Reminders', 'Set up daily study reminders to stay on track!')}>
                <Text style={dynamicStyles.settingOptionText}>Study Reminders</Text>
                <ChevronRight size={16} color={colors.textMuted} />
              </TouchableOpacity>

              <TouchableOpacity style={dynamicStyles.settingOption} onPress={() => Alert.alert('Difficulty Level', 'Adjust the difficulty of questions and content')}>
                <Text style={dynamicStyles.settingOptionText}>Default Difficulty Level</Text>
                <ChevronRight size={16} color={colors.textMuted} />
              </TouchableOpacity>
            </View>

            <View style={dynamicStyles.settingSection}>
              <Text style={dynamicStyles.settingSectionTitle}>🔧 App Preferences</Text>

              <TouchableOpacity style={dynamicStyles.settingOption} onPress={() => Alert.alert('Language', 'Choose your preferred language')}>
                <Text style={dynamicStyles.settingOptionText}>Language</Text>
                <ChevronRight size={16} color={colors.textMuted} />
              </TouchableOpacity>

              <TouchableOpacity style={dynamicStyles.settingOption} onPress={() => Alert.alert('Data Usage', 'Manage offline content and data usage')}>
                <Text style={dynamicStyles.settingOptionText}>Data & Storage</Text>
                <ChevronRight size={16} color={colors.textMuted} />
              </TouchableOpacity>
            </View>

            <View style={dynamicStyles.settingSection}>
              <Text style={dynamicStyles.settingSectionTitle}>ℹ️ About</Text>

              <TouchableOpacity style={dynamicStyles.settingOption} onPress={() => Alert.alert('Help & Support', 'Get help with using the app')}>
                <Text style={dynamicStyles.settingOptionText}>Help & Support</Text>
                <ChevronRight size={16} color={colors.textMuted} />
              </TouchableOpacity>

              <TouchableOpacity style={dynamicStyles.settingOption} onPress={() => Alert.alert('About', 'Education App v1.0.0\nBuilt with React Native & Expo')}>
                <Text style={dynamicStyles.settingOptionText}>About App</Text>
                <ChevronRight size={16} color={colors.textMuted} />
              </TouchableOpacity>
            </View>
          </ScrollView>
        </View>
      </View>
    </Modal>
  );

  return (
    <ScrollView style={dynamicStyles.container} showsVerticalScrollIndicator={false}>
      {/* Header */}
      <LinearGradient
        colors={[colors.primary, colors.primaryDark]}
        style={dynamicStyles.header}
      >
        <View style={dynamicStyles.profileSection}>
          <View style={dynamicStyles.avatarContainer}>
            <LinearGradient
              colors={[colors.accentLight, colors.accent]}
              style={dynamicStyles.avatar}
            >
              <User size={32} color="#ffffff" />
            </LinearGradient>
            <TouchableOpacity style={dynamicStyles.cameraButton}>
              <Camera size={16} color="#ffffff" />
            </TouchableOpacity>
          </View>

          <View style={dynamicStyles.profileInfo}>
            <View style={dynamicStyles.nameSection}>
              <Text style={dynamicStyles.userName}>{userName}</Text>
              <TouchableOpacity style={dynamicStyles.editButton}>
                <Edit size={16} color="#ffffff" />
              </TouchableOpacity>
            </View>
            <Text style={dynamicStyles.userEmail}>{userEmail}</Text>
            <View style={dynamicStyles.levelBadge}>
              <Text style={dynamicStyles.levelText}>🎓 {userStats.level} Level</Text>
            </View>
          </View>
        </View>
      </LinearGradient>

      {/* Stats Overview */}
      <View style={dynamicStyles.statsSection}>
        <Text style={dynamicStyles.sectionTitle}>📊 Learning Statistics</Text>
        <View style={dynamicStyles.statsGrid}>
          <View style={dynamicStyles.statCard}>
            <LinearGradient
              colors={[colors.accent + '15', colors.accent + '05']}
              style={dynamicStyles.statGradient}
            >
              <Text style={dynamicStyles.statValue}>{userStats.coursesCompleted}</Text>
              <Text style={dynamicStyles.statLabel}>📚 Courses Completed</Text>
            </LinearGradient>
          </View>

          <View style={dynamicStyles.statCard}>
            <LinearGradient
              colors={[colors.accentLight + '15', colors.accentLight + '05']}
              style={dynamicStyles.statGradient}
            >
              <Text style={dynamicStyles.statValue}>{userStats.totalHours}h</Text>
              <Text style={dynamicStyles.statLabel}>⏰ Total Study Time</Text>
            </LinearGradient>
          </View>

          <View style={dynamicStyles.statCard}>
            <LinearGradient
              colors={[colors.warning + '15', colors.warning + '05']}
              style={dynamicStyles.statGradient}
            >
              <Text style={dynamicStyles.statValue}>{userStats.streak}</Text>
              <Text style={dynamicStyles.statLabel}>🔥 Day Streak</Text>
            </LinearGradient>
          </View>

          <View style={dynamicStyles.statCard}>
            <LinearGradient
              colors={['#8B5CF615', '#8B5CF605']}
              style={dynamicStyles.statGradient}
            >
              <Text style={dynamicStyles.statValue}>{userStats.achievements}</Text>
              <Text style={dynamicStyles.statLabel}>🏆 Achievements</Text>
            </LinearGradient>
          </View>
        </View>
      </View>

      {/* Settings */}
      <View style={dynamicStyles.section}>
        <Text style={dynamicStyles.sectionTitle}>⚙️ Preferences</Text>
        <View style={dynamicStyles.settingsContainer}>
          {profileSettings.map(renderSettingItem)}
        </View>
      </View>

      {/* Menu Items */}
      <View style={dynamicStyles.section}>
        <Text style={dynamicStyles.sectionTitle}>📋 More Options</Text>
        <View style={dynamicStyles.settingsContainer}>
          {menuItems.map(renderSettingItem)}
        </View>
      </View>

      {/* Learning Goals */}
      <View style={dynamicStyles.section}>
        <Text style={dynamicStyles.sectionTitle}>🎯 Learning Goals</Text>
        <TouchableOpacity style={dynamicStyles.goalCard}>
          <LinearGradient
            colors={[colors.accent + '08', colors.surface]}
            style={dynamicStyles.goalGradient}
          >
            <View style={dynamicStyles.goalHeader}>
              <View style={dynamicStyles.goalIcon}>
                <BookOpen size={20} color={colors.accent} />
              </View>
              <Text style={dynamicStyles.goalTitle}>📅 Weekly Study Goal</Text>
            </View>

            <View style={dynamicStyles.goalProgress}>
              <View style={dynamicStyles.goalProgressBar}>
                <View style={[dynamicStyles.goalProgressFill, { width: '85%' }]} />
              </View>
              <Text style={dynamicStyles.goalProgressText}>⏰ 17/20 hours this week</Text>
            </View>

            <Text style={dynamicStyles.goalDescription}>
              You're doing great! 🎉 Keep up the momentum to reach your weekly goal. 💪
            </Text>
          </LinearGradient>
        </TouchableOpacity>
      </View>

      {/* Logout */}
      <View style={dynamicStyles.section}>
        <TouchableOpacity
          style={[dynamicStyles.logoutButton, { backgroundColor: colors.primary }]}
          onPress={() => {
            console.log('🧪 TEST BUTTON - Direct signOut call!');
            signOut();
          }}
        >
          <Text style={[dynamicStyles.logoutText, { color: 'white' }]}>🚪 Sign Out</Text>
        </TouchableOpacity>
      </View>

      <View style={dynamicStyles.bottomSpacer} />

      {/* Modals */}
      <SecurityModal />
      <AchievementsModal />
      <SettingsModal />
    </ScrollView>
  );
}

const createStyles = (colors: any) => StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.background,
  },
  header: {
    paddingTop: 60,
    paddingBottom: 30,
    paddingHorizontal: 20,
  },
  profileSection: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  avatarContainer: {
    position: 'relative',
    marginRight: 16,
  },
  avatar: {
    width: 80,
    height: 80,
    borderRadius: 40,
    alignItems: 'center',
    justifyContent: 'center',
  },
  cameraButton: {
    position: 'absolute',
    bottom: 0,
    right: 0,
    width: 28,
    height: 28,
    borderRadius: 14,
    backgroundColor: colors.accent,
    alignItems: 'center',
    justifyContent: 'center',
    borderWidth: 2,
    borderColor: '#ffffff',
  },
  profileInfo: {
    flex: 1,
  },
  nameSection: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  userName: {
    fontSize: 22,
    fontWeight: '700',
    color: '#ffffff',
    marginRight: 8,
  },
  editButton: {
    padding: 4,
  },
  userEmail: {
    fontSize: 14,
    color: '#e2e8f0',
    marginBottom: 8,
  },
  levelBadge: {
    alignSelf: 'flex-start',
    backgroundColor: '#ffffff20',
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 12,
  },
  levelText: {
    fontSize: 12,
    fontWeight: '600',
    color: '#ffffff',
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
    color: colors.text,
    marginBottom: 16,
  },
  statsGrid: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 12,
  },
  statCard: {
    width: '48%',
  },
  statGradient: {
    padding: 16,
    borderRadius: 16,
    backgroundColor: colors.surface,
    alignItems: 'center',
    shadowColor: colors.shadow,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  statValue: {
    fontSize: 24,
    fontWeight: '700',
    color: colors.text,
    marginBottom: 4,
  },
  statLabel: {
    fontSize: 12,
    color: colors.textSecondary,
    textAlign: 'center',
  },
  settingsContainer: {
    backgroundColor: colors.surface,
    borderRadius: 16,
    shadowColor: colors.shadow,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  settingItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 20,
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: colors.divider,
  },
  settingIcon: {
    width: 40,
    height: 40,
    borderRadius: 10,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 16,
  },
  settingContent: {
    flex: 1,
  },
  settingTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: colors.text,
    marginBottom: 2,
  },
  settingSubtitle: {
    fontSize: 13,
    color: colors.textSecondary,
  },
  goalCard: {
    marginBottom: 16,
  },
  goalGradient: {
    padding: 20,
    borderRadius: 16,
    backgroundColor: colors.surface,
    shadowColor: colors.shadow,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
  },
  goalHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
  },
  goalIcon: {
    width: 36,
    height: 36,
    borderRadius: 8,
    backgroundColor: colors.primary + '15',
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 12,
  },
  goalTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: colors.text,
  },
  goalProgress: {
    marginBottom: 12,
  },
  goalProgressBar: {
    height: 8,
    backgroundColor: colors.border,
    borderRadius: 4,
    overflow: 'hidden',
    marginBottom: 8,
  },
  goalProgressFill: {
    height: '100%',
    backgroundColor: colors.primary,
    borderRadius: 4,
  },
  goalProgressText: {
    fontSize: 14,
    fontWeight: '600',
    color: colors.text,
  },
  goalDescription: {
    fontSize: 14,
    color: colors.textSecondary,
    lineHeight: 20,
  },
  logoutButton: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    backgroundColor: colors.surface,
    paddingVertical: 16,
    borderRadius: 16,
    gap: 8,
    shadowColor: colors.shadow,
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
    elevation: 3,
    borderWidth: 1,
    borderColor: colors.error + '30',
  },
  logoutText: {
    fontSize: 16,
    fontWeight: '600',
    color: colors.error,
  },
  bottomSpacer: {
    height: 40,
  },

  // Modal styles
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: colors.surface,
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    maxHeight: '80%',
    minHeight: '50%',
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: colors.divider,
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: colors.text,
  },
  modalBody: {
    flex: 1,
    padding: 20,
  },

  // Security modal styles
  securityItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: colors.divider,
  },
  securityItemContent: {
    flex: 1,
    marginLeft: 12,
  },
  securityItemTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: colors.text,
    marginBottom: 2,
  },
  securityItemSubtitle: {
    fontSize: 14,
    color: colors.textSecondary,
  },

  // Achievement modal styles
  achievementItem: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: colors.divider,
  },
  achievementIcon: {
    width: 48,
    height: 48,
    borderRadius: 24,
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 16,
  },
  achievementContent: {
    flex: 1,
  },
  achievementTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: colors.text,
    marginBottom: 4,
  },
  achievementDescription: {
    fontSize: 14,
    color: colors.textSecondary,
    marginBottom: 2,
  },
  achievementDate: {
    fontSize: 12,
    color: colors.textMuted,
  },

  // Settings modal styles
  settingSection: {
    marginBottom: 24,
  },
  settingSectionTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: colors.text,
    marginBottom: 12,
  },
  settingOption: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    paddingVertical: 12,
    borderBottomWidth: 1,
    borderBottomColor: colors.divider,
  },
  settingOptionText: {
    fontSize: 16,
    color: colors.text,
  },
});