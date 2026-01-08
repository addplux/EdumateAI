/**
 * Custom Tab Bar Component
 * Provides enhanced customization for navigation tabs
 */

import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet, Platform } from 'react-native';
import { useTheme } from '../hooks/useTheme';
import { useResponsive } from '../hooks/useResponsive';
import { COLORS, getResponsiveValue, getResponsiveFontSize } from '../styles/responsive';

interface TabItem {
  name: string;
  title: string;
  icon: React.ComponentType<any>;
  focused: boolean;
  onPress: () => void;
}

interface CustomTabBarProps {
  tabs: TabItem[];
}

export default function CustomTabBar({ tabs }: CustomTabBarProps) {
  const { colors } = useTheme();
  const { isPhone, isSmallScreen } = useResponsive();

  return (
    <View style={[
      styles.container,
      {
        backgroundColor: colors.tabBarBackground,
        borderTopColor: colors.tabBarBorder,
        height: isSmallScreen ? 70 : isPhone ? 80 : 90,
        paddingHorizontal: getResponsiveValue(8, 16),
        paddingVertical: getResponsiveValue(6, 10),
      }
    ]}>
      <View style={styles.tabsContainer}>
        {tabs.map((tab, index) => {
          const IconComponent = tab.icon;
          const isActive = tab.focused;
          
          return (
            <TouchableOpacity
              key={tab.name}
              style={[
                styles.tabItem,
                {
                  backgroundColor: isActive ? colors.tabBarActive + '15' : 'transparent',
                  borderRadius: getResponsiveValue(8, 12),
                  paddingHorizontal: getResponsiveValue(8, 12),
                  paddingVertical: getResponsiveValue(6, 8),
                  marginHorizontal: getResponsiveValue(2, 4),
                }
              ]}
              onPress={tab.onPress}
              activeOpacity={0.7}
            >
              <View style={styles.tabContent}>
                <IconComponent
                  size={getResponsiveValue(18, 22)}
                  color={isActive ? colors.tabBarActive : colors.tabBarInactive}
                  strokeWidth={isActive ? 2.5 : 2}
                />
                <Text
                  style={[
                    styles.tabLabel,
                    {
                      color: isActive ? colors.tabBarActive : colors.tabBarInactive,
                      fontSize: getResponsiveFontSize(10, 12),
                      fontWeight: isActive ? '700' : '600',
                    }
                  ]}
                  numberOfLines={1}
                >
                  {tab.title}
                </Text>
              </View>
              
              {/* Active indicator */}
              {isActive && (
                <View
                  style={[
                    styles.activeIndicator,
                    {
                      backgroundColor: colors.tabBarActive,
                      height: getResponsiveValue(2, 3),
                      borderRadius: getResponsiveValue(1, 1.5),
                    }
                  ]}
                />
              )}
            </TouchableOpacity>
          );
        })}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    borderTopWidth: 1,
    shadowColor: '#000',
    shadowOffset: {
      width: 0,
      height: -2,
    },
    shadowOpacity: 0.1,
    shadowRadius: 3,
    elevation: 5,
  },
  tabsContainer: {
    flexDirection: 'row',
    justifyContent: 'flex-start',
    alignItems: 'center',
    flex: 1,
  },
  tabItem: {
    flexDirection: 'column',
    alignItems: 'center',
    justifyContent: 'center',
    position: 'relative',
    minWidth: 60,
  },
  tabContent: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 6,
  },
  tabLabel: {
    textAlign: 'center',
    marginTop: 2,
  },
  activeIndicator: {
    position: 'absolute',
    bottom: -1,
    left: '50%',
    marginLeft: -15,
    width: 30,
  },
});













