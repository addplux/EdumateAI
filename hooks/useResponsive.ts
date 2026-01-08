/**
 * Responsive design hook for mobile optimization
 */

import { useState, useEffect } from 'react';
import { Dimensions, Platform } from 'react-native';

interface ScreenDimensions {
  width: number;
  height: number;
  isSmallScreen: boolean;
  isMediumScreen: boolean;
  isLargeScreen: boolean;
  isTablet: boolean;
  isPhone: boolean;
  isDesktop: boolean;
  isMobile: boolean;
}

export function useResponsive(): ScreenDimensions {
  const [dimensions, setDimensions] = useState(() => {
    const { width, height } = Dimensions.get('window');
    return {
      width,
      height,
      isSmallScreen: width < 375,
      isMediumScreen: width >= 375 && width < 414,
      isLargeScreen: width >= 414,
      isTablet: width >= 768 && width < 1024,
      isPhone: width < 768,
      isDesktop: width >= 1024,
      isMobile: width < 1024,
    };
  });

  useEffect(() => {
    const subscription = Dimensions.addEventListener('change', ({ window }) => {
      setDimensions({
        width: window.width,
        height: window.height,
        isSmallScreen: window.width < 375,
        isMediumScreen: window.width >= 375 && window.width < 414,
        isLargeScreen: window.width >= 414,
        isTablet: window.width >= 768 && window.width < 1024,
        isPhone: window.width < 768,
        isDesktop: window.width >= 1024,
        isMobile: window.width < 1024,
      });
    });

    return () => subscription?.remove();
  }, []);

  return dimensions;
}

export const getResponsiveValue = (
  phone: number,
  tablet: number = phone * 1.5,
  desktop: number = phone * 2
): number => {
  const { width } = Dimensions.get('window');
  
  if (width < 768) return phone;
  if (width < 1024) return tablet;
  return desktop;
};

export const getResponsiveFontSize = (
  phone: number,
  tablet: number = phone * 1.2,
  desktop: number = phone * 1.4
): number => {
  const { width } = Dimensions.get('window');
  
  if (width < 768) return phone;
  if (width < 1024) return tablet;
  return desktop;
};


