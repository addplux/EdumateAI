/**
 * Animation hooks for smooth transitions
 */

import { useRef, useEffect } from 'react';
import { Animated, Easing } from 'react-native';

export function useFadeIn(duration: number = 300, delay: number = 0) {
  const fadeAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    const timer = setTimeout(() => {
      Animated.timing(fadeAnim, {
        toValue: 1,
        duration,
        useNativeDriver: true,
        easing: Easing.out(Easing.quad),
      }).start();
    }, delay);

    return () => clearTimeout(timer);
  }, [fadeAnim, duration, delay]);

  return fadeAnim;
}

export function useSlideIn(direction: 'up' | 'down' | 'left' | 'right' = 'up', duration: number = 300) {
  const slideAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    Animated.timing(slideAnim, {
      toValue: 1,
      duration,
      useNativeDriver: true,
      easing: Easing.out(Easing.back(1.2)),
    }).start();
  }, [slideAnim, duration]);

  const getTransform = () => {
    const translateValue = 50;
    
    switch (direction) {
      case 'up':
        return { translateY: slideAnim.interpolate({
          inputRange: [0, 1],
          outputRange: [translateValue, 0],
        }) };
      case 'down':
        return { translateY: slideAnim.interpolate({
          inputRange: [0, 1],
          outputRange: [-translateValue, 0],
        }) };
      case 'left':
        return { translateX: slideAnim.interpolate({
          inputRange: [0, 1],
          outputRange: [translateValue, 0],
        }) };
      case 'right':
        return { translateX: slideAnim.interpolate({
          inputRange: [0, 1],
          outputRange: [-translateValue, 0],
        }) };
      default:
        return { translateY: slideAnim.interpolate({
          inputRange: [0, 1],
          outputRange: [translateValue, 0],
        }) };
    }
  };

  return getTransform();
}

export function useScaleIn(duration: number = 300, delay: number = 0) {
  const scaleAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    const timer = setTimeout(() => {
      Animated.spring(scaleAnim, {
        toValue: 1,
        useNativeDriver: true,
        tension: 100,
        friction: 8,
      }).start();
    }, delay);

    return () => clearTimeout(timer);
  }, [scaleAnim, duration, delay]);

  return {
    transform: [{ scale: scaleAnim }],
  };
}

export function useBounceIn(duration: number = 500) {
  const bounceAnim = useRef(new Animated.Value(0)).current;

  useEffect(() => {
    Animated.sequence([
      Animated.timing(bounceAnim, {
        toValue: 1.2,
        duration: duration * 0.6,
        useNativeDriver: true,
        easing: Easing.out(Easing.quad),
      }),
      Animated.timing(bounceAnim, {
        toValue: 1,
        duration: duration * 0.4,
        useNativeDriver: true,
        easing: Easing.out(Easing.quad),
      }),
    ]).start();
  }, [bounceAnim, duration]);

  return {
    transform: [{ scale: bounceAnim }],
  };
}

export function usePulseAnimation() {
  const pulseAnim = useRef(new Animated.Value(1)).current;

  useEffect(() => {
    const createPulse = () => {
      Animated.sequence([
        Animated.timing(pulseAnim, {
          toValue: 1.1,
          duration: 1000,
          useNativeDriver: true,
          easing: Easing.inOut(Easing.quad),
        }),
        Animated.timing(pulseAnim, {
          toValue: 1,
          duration: 1000,
          useNativeDriver: true,
          easing: Easing.inOut(Easing.quad),
        }),
      ]).start(() => createPulse());
    };

    createPulse();
  }, [pulseAnim]);

  return {
    transform: [{ scale: pulseAnim }],
  };
}

export function useShakeAnimation() {
  const shakeAnim = useRef(new Animated.Value(0)).current;

  const shake = () => {
    Animated.sequence([
      Animated.timing(shakeAnim, { toValue: 10, duration: 100, useNativeDriver: true }),
      Animated.timing(shakeAnim, { toValue: -10, duration: 100, useNativeDriver: true }),
      Animated.timing(shakeAnim, { toValue: 10, duration: 100, useNativeDriver: true }),
      Animated.timing(shakeAnim, { toValue: 0, duration: 100, useNativeDriver: true }),
    ]).start();
  };

  return {
    transform: [{ translateX: shakeAnim }],
    shake,
  };
}













