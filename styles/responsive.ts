/**
 * Responsive design system for mobile optimization
 */

import { StyleSheet, Dimensions, Platform } from 'react-native';

const { width: screenWidth, height: screenHeight } = Dimensions.get('window');

// Breakpoints
export const BREAKPOINTS = {
  phone: 375,
  phoneLarge: 414,
  tablet: 768,
  desktop: 1024,
};

// Spacing system
export const SPACING = {
  xs: 4,
  sm: 8,
  md: 16,
  lg: 24,
  xl: 32,
  xxl: 48,
};

// Font sizes
export const FONT_SIZES = {
  xs: 12,
  sm: 14,
  md: 16,
  lg: 18,
  xl: 20,
  xxl: 24,
  xxxl: 32,
};

// Responsive values
export const getResponsiveValue = (phone: number, tablet?: number, desktop?: number) => {
  if (screenWidth < BREAKPOINTS.tablet) return phone;
  if (screenWidth < BREAKPOINTS.desktop) return tablet || phone * 1.5;
  return desktop || phone * 2;
};

export const getResponsiveFontSize = (phone: number, tablet?: number, desktop?: number) => {
  if (screenWidth < BREAKPOINTS.tablet) return phone;
  if (screenWidth < BREAKPOINTS.desktop) return tablet || phone * 1.2;
  return desktop || phone * 1.4;
};

// Screen dimensions
export const SCREEN = {
  width: screenWidth,
  height: screenHeight,
  isSmallScreen: screenWidth < BREAKPOINTS.phone,
  isPhone: screenWidth < BREAKPOINTS.tablet,
  isTablet: screenWidth >= BREAKPOINTS.tablet && screenWidth < BREAKPOINTS.desktop,
  isDesktop: screenWidth >= BREAKPOINTS.desktop,
};

// Common responsive styles
export const responsiveStyles = StyleSheet.create({
  container: {
    flex: 1,
    paddingHorizontal: getResponsiveValue(16, 24, 32),
  },
  
  safeArea: {
    flex: 1,
    paddingTop: Platform.OS === 'ios' ? 44 : 24,
  },
  
  header: {
    paddingHorizontal: getResponsiveValue(16, 24),
    paddingVertical: getResponsiveValue(12, 16),
  },
  
  card: {
    backgroundColor: '#ffffff',
    borderRadius: getResponsiveValue(12, 16),
    padding: getResponsiveValue(16, 20, 24),
    marginVertical: getResponsiveValue(8, 12),
    shadowColor: '#000',
    shadowOffset: { width: 0, height: getResponsiveValue(2, 4) },
    shadowOpacity: 0.1,
    shadowRadius: getResponsiveValue(4, 8),
    elevation: getResponsiveValue(2, 4),
  },
  
  button: {
    paddingVertical: getResponsiveValue(12, 16),
    paddingHorizontal: getResponsiveValue(24, 32),
    borderRadius: getResponsiveValue(8, 12),
    alignItems: 'center',
    justifyContent: 'center',
  },
  
  input: {
    borderWidth: 1,
    borderColor: '#e2e8f0',
    borderRadius: getResponsiveValue(8, 12),
    paddingVertical: getResponsiveValue(12, 16),
    paddingHorizontal: getResponsiveValue(16, 20),
    fontSize: getResponsiveFontSize(16, 18),
  },
  
  text: {
    fontSize: getResponsiveFontSize(16, 18),
    lineHeight: getResponsiveFontSize(24, 28),
  },
  
  title: {
    fontSize: getResponsiveFontSize(24, 28, 32),
    fontWeight: '700',
    lineHeight: getResponsiveFontSize(32, 36, 40),
  },
  
  subtitle: {
    fontSize: getResponsiveFontSize(18, 20, 24),
    fontWeight: '600',
    lineHeight: getResponsiveFontSize(24, 28, 32),
  },
  
  caption: {
    fontSize: getResponsiveFontSize(12, 14),
    lineHeight: getResponsiveFontSize(16, 20),
  },
});

// Animation configurations
export const ANIMATIONS = {
  fadeIn: {
    duration: 300,
    easing: 'ease-out',
  },
  
  slideIn: {
    duration: 400,
    easing: 'ease-out',
  },
  
  scaleIn: {
    duration: 300,
    easing: 'ease-out',
  },
  
  bounceIn: {
    duration: 500,
    easing: 'ease-out',
  },
};

// Color system
export const COLORS = {
  primary: '#1d9bf0',
  primaryDark: '#1a8cd8',
  secondary: '#8b5cf6',
  success: '#10b981',
  warning: '#f59e0b',
  error: '#ef4444',
  info: '#3b82f6',
  
  // Grays
  gray50: '#f9fafb',
  gray100: '#f3f4f6',
  gray200: '#e5e7eb',
  gray300: '#d1d5db',
  gray400: '#9ca3af',
  gray500: '#6b7280',
  gray600: '#4b5563',
  gray700: '#374151',
  gray800: '#1f2937',
  gray900: '#111827',
  
  // Backgrounds
  background: '#ffffff',
  backgroundSecondary: '#f8fafc',
  backgroundTertiary: '#f1f5f9',
  
  // Text
  textPrimary: '#111827',
  textSecondary: '#6b7280',
  textTertiary: '#9ca3af',
  textInverse: '#ffffff',
  
  // Borders
  border: '#e5e7eb',
  borderLight: '#f3f4f6',
  borderDark: '#d1d5db',
};

// Typography
export const TYPOGRAPHY = {
  fontFamily: {
    regular: Platform.OS === 'ios' ? 'System' : 'Roboto',
    medium: Platform.OS === 'ios' ? 'System' : 'Roboto-Medium',
    bold: Platform.OS === 'ios' ? 'System' : 'Roboto-Bold',
  },
  
  fontWeight: {
    light: '300',
    regular: '400',
    medium: '500',
    semibold: '600',
    bold: '700',
    extrabold: '800',
  },
};

// Layout helpers
export const LAYOUT = {
  centerContent: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  
  row: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  
  column: {
    flexDirection: 'column',
  },
  
  spaceBetween: {
    justifyContent: 'space-between',
  },
  
  spaceAround: {
    justifyContent: 'space-around',
  },
  
  spaceEvenly: {
    justifyContent: 'space-evenly',
  },
  
  flexWrap: {
    flexWrap: 'wrap',
  },
  
  flexGrow: {
    flexGrow: 1,
  },
  
  flexShrink: {
    flexShrink: 1,
  },
};













