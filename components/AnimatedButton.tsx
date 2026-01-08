/**
 * Animated Button Component with responsive design
 */

import React, { ReactNode } from 'react';
import { Text, StyleSheet, TouchableOpacity, ViewStyle, TextStyle } from 'react-native';
import Animated, { 
  useSharedValue, 
  useAnimatedStyle, 
  withSpring, 
  withTiming,
  withSequence,
  runOnJS
} from 'react-native-reanimated';
import { useResponsive } from '../hooks/useResponsive';
import { COLORS, TYPOGRAPHY } from '../styles/responsive';

interface AnimatedButtonProps {
  children: ReactNode;
  onPress: () => void;
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  disabled?: boolean;
  loading?: boolean;
  style?: ViewStyle;
  textStyle?: TextStyle;
  animated?: boolean;
  haptic?: boolean;
}

export default function AnimatedButton({
  children,
  onPress,
  variant = 'primary',
  size = 'md',
  disabled = false,
  loading = false,
  style,
  textStyle,
  animated = true,
  haptic = true,
}: AnimatedButtonProps) {
  const { isPhone } = useResponsive();
  
  const scale = useSharedValue(1);
  const opacity = useSharedValue(1);
  const rotation = useSharedValue(0);

  const animatedStyle = useAnimatedStyle(() => ({
    transform: [
      { scale: scale.value },
      { rotate: `${rotation.value}deg` }
    ],
    opacity: opacity.value,
  }));

  const handlePress = () => {
    if (disabled || loading) return;
    
    if (animated) {
      // Press animation
      scale.value = withSequence(
        withSpring(0.95, { damping: 15, stiffness: 300 }),
        withSpring(1, { damping: 15, stiffness: 300 })
      );
      
      // Haptic feedback simulation
      if (haptic) {
        // You can add haptic feedback here
        // Haptics.impactAsync(Haptics.ImpactFeedbackStyle.Medium);
      }
    }
    
    onPress();
  };

  const handlePressIn = () => {
    if (animated && !disabled && !loading) {
      scale.value = withSpring(0.95, { damping: 15, stiffness: 300 });
      opacity.value = withTiming(0.8, { duration: 100 });
    }
  };

  const handlePressOut = () => {
    if (animated && !disabled && !loading) {
      scale.value = withSpring(1, { damping: 15, stiffness: 300 });
      opacity.value = withTiming(1, { duration: 100 });
    }
  };

  const getVariantStyles = () => {
    switch (variant) {
      case 'primary':
        return {
          backgroundColor: disabled ? COLORS.gray300 : COLORS.primary,
          borderColor: 'transparent',
        };
      case 'secondary':
        return {
          backgroundColor: disabled ? COLORS.gray300 : COLORS.secondary,
          borderColor: 'transparent',
        };
      case 'outline':
        return {
          backgroundColor: 'transparent',
          borderColor: disabled ? COLORS.gray300 : COLORS.primary,
          borderWidth: 1,
        };
      case 'ghost':
        return {
          backgroundColor: 'transparent',
          borderColor: 'transparent',
        };
      default:
        return {
          backgroundColor: disabled ? COLORS.gray300 : COLORS.primary,
          borderColor: 'transparent',
        };
    }
  };

  const getSizeStyles = () => {
    const basePadding = isPhone ? 12 : 16;
    const baseFontSize = isPhone ? 14 : 16;
    
    switch (size) {
      case 'sm':
        return {
          paddingVertical: basePadding * 0.75,
          paddingHorizontal: basePadding * 1.5,
          fontSize: baseFontSize * 0.875,
        };
      case 'lg':
        return {
          paddingVertical: basePadding * 1.5,
          paddingHorizontal: basePadding * 2,
          fontSize: baseFontSize * 1.125,
        };
      default:
        return {
          paddingVertical: basePadding,
          paddingHorizontal: basePadding * 2,
          fontSize: baseFontSize,
        };
    }
  };

  const getTextColor = () => {
    if (disabled) return COLORS.gray500;
    
    switch (variant) {
      case 'outline':
      case 'ghost':
        return COLORS.primary;
      default:
        return COLORS.textInverse;
    }
  };

  const sizeStyles = getSizeStyles();
  const variantStyles = getVariantStyles();

  return (
    <Animated.View style={[animatedStyle]}>
      <TouchableOpacity
        onPress={handlePress}
        onPressIn={handlePressIn}
        onPressOut={handlePressOut}
        disabled={disabled || loading}
        activeOpacity={0.8}
        style={[
          styles.button,
          {
            borderRadius: isPhone ? 8 : 12,
            ...variantStyles,
            ...sizeStyles,
          },
          style,
        ]}
      >
        <Text
          style={[
            styles.text,
            {
              fontSize: sizeStyles.fontSize,
              color: getTextColor(),
              fontWeight: TYPOGRAPHY.fontWeight.semibold,
            },
            textStyle,
          ]}
        >
          {loading ? 'Loading...' : children}
        </Text>
      </TouchableOpacity>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  button: {
    alignItems: 'center',
    justifyContent: 'center',
    flexDirection: 'row',
  },
  text: {
    textAlign: 'center',
  },
});













