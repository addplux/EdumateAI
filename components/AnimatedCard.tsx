/**
 * Animated Card Component with responsive design
 */

import React, { ReactNode } from 'react';
import { View, StyleSheet, TouchableOpacity, ViewStyle } from 'react-native';
import Animated, { useSharedValue, useAnimatedStyle, withSpring, withTiming } from 'react-native-reanimated';
import { useResponsive } from '../hooks/useResponsive';
import { responsiveStyles, COLORS } from '../styles/responsive';

interface AnimatedCardProps {
  children: ReactNode;
  onPress?: () => void;
  style?: ViewStyle;
  animated?: boolean;
  pressable?: boolean;
  shadow?: boolean;
  borderRadius?: number;
  padding?: number;
  margin?: number;
  backgroundColor?: string;
}

export default function AnimatedCard({
  children,
  onPress,
  style,
  animated = true,
  pressable = true,
  shadow = true,
  borderRadius,
  padding,
  margin,
  backgroundColor = COLORS.background,
}: AnimatedCardProps) {
  const { isPhone } = useResponsive();
  
  const scale = useSharedValue(1);
  const opacity = useSharedValue(1);

  const animatedStyle = useAnimatedStyle(() => ({
    transform: [{ scale: scale.value }],
    opacity: opacity.value,
  }));

  const handlePressIn = () => {
    if (animated && pressable) {
      scale.value = withSpring(0.95, { damping: 15, stiffness: 300 });
      opacity.value = withTiming(0.8, { duration: 100 });
    }
  };

  const handlePressOut = () => {
    if (animated && pressable) {
      scale.value = withSpring(1, { damping: 15, stiffness: 300 });
      opacity.value = withTiming(1, { duration: 100 });
    }
  };

  const cardStyle = [
    styles.card,
    {
      borderRadius: borderRadius || (isPhone ? 12 : 16),
      padding: padding || (isPhone ? 16 : 20),
      margin: margin || (isPhone ? 8 : 12),
      backgroundColor,
      ...(shadow && {
        shadowColor: COLORS.gray900,
        shadowOffset: { width: 0, height: isPhone ? 2 : 4 },
        shadowOpacity: 0.1,
        shadowRadius: isPhone ? 4 : 8,
        elevation: isPhone ? 2 : 4,
      }),
    },
    style,
  ];

  if (pressable && onPress) {
    return (
      <TouchableOpacity
        onPress={onPress}
        onPressIn={handlePressIn}
        onPressOut={handlePressOut}
        activeOpacity={0.8}
      >
        <Animated.View style={[cardStyle, animatedStyle]}>
          {children}
        </Animated.View>
      </TouchableOpacity>
    );
  }

  return (
    <Animated.View style={[cardStyle, animatedStyle]}>
      {children}
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: COLORS.background,
  },
});













