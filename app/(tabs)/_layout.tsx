import { Tabs } from 'expo-router';
import { 
  Chrome as Home, 
  BookOpen, 
  ChartBar as BarChart3, 
  User, 
  Code, 
  Terminal, 
  PlayCircle,
  Sparkles
} from 'lucide-react-native';
import { useTheme } from '../../hooks/useTheme';
import { useResponsive } from '../../hooks/useResponsive';
import { COLORS } from '../../styles/responsive';
import { Platform } from 'react-native';

export default function TabLayout() {
  const { colors } = useTheme();
  const { isPhone, isSmallScreen, isDesktop, isTablet, isMobile } = useResponsive();

  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarStyle: {
          backgroundColor: colors.tabBarBackground,
          borderTopWidth: 1,
          borderTopColor: colors.tabBarBorder,
          height: isSmallScreen ? 70 : isPhone ? 80 : isTablet ? 90 : isDesktop ? 100 : 90,
          paddingBottom: isSmallScreen ? 8 : isPhone ? 12 : isTablet ? 16 : isDesktop ? 20 : 16,
          paddingTop: isSmallScreen ? 6 : isPhone ? 8 : isTablet ? 10 : isDesktop ? 12 : 10,
          paddingHorizontal: isSmallScreen ? 8 : isPhone ? 12 : isTablet ? 16 : isDesktop ? 24 : 16,
        },
        tabBarActiveTintColor: colors.tabBarActive,
        tabBarInactiveTintColor: colors.tabBarInactive,
        tabBarLabelStyle: {
          fontSize: isSmallScreen ? 10 : isPhone ? 11 : isTablet ? 12 : isDesktop ? 14 : 12,
          fontWeight: '600',
          marginTop: 2,
        },
        tabBarIconStyle: {
          marginTop: 2,
        },
        // Simple tab bar styling
        tabBarShowLabel: true,
        tabBarLabelPosition: 'below-icon',
        tabBarAllowFontScaling: true,
        tabBarHideOnKeyboard: Platform.OS === 'ios',
      }}>
      <Tabs.Screen
        name="index"
        options={{
          title: 'Dashboard',
          tabBarIcon: ({ size, color }) => (
            <Home size={size} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="learn"
        options={{
          title: 'Learn',
          tabBarIcon: ({ size, color }) => (
            <BookOpen size={size} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="tutor"
        options={{
          title: 'CodeMate',
          tabBarIcon: ({ size, color }) => (
            <Code size={size} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="video-player"
        options={{
          title: 'Studio',
          tabBarIcon: ({ size, color }) => (
            <PlayCircle size={size} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="programming-qa"
        options={{
          title: 'Q&A',
          tabBarIcon: ({ size, color }) => (
            <Terminal size={size} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="progress"
        options={{
          title: 'Progress',
          tabBarIcon: ({ size, color }) => (
            <BarChart3 size={size} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="profile"
        options={{
          title: 'Profile',
          tabBarIcon: ({ size, color }) => (
            <User size={size} color={color} />
          ),
        }}
      />
    </Tabs>
  );
}