import { Platform } from 'react-native';

/**
 * Web-specific utility functions
 */

/**
 * Check if running on web platform
 */
export const isWeb = Platform.OS === 'web';

/**
 * Check if running in browser (not just web platform, but actual browser)
 */
export const isBrowser = typeof window !== 'undefined' && isWeb;

/**
 * Get user agent string (web only)
 */
export const getUserAgent = (): string => {
  if (isBrowser) {
    return window.navigator.userAgent;
  }
  return '';
};

/**
 * Check if device is mobile based on user agent
 */
export const isMobileDevice = (): boolean => {
  if (!isBrowser) return false;
  const ua = getUserAgent();
  return /Android|webOS|iPhone|iPad|iPod|BlackBerry|IEMobile|Opera Mini/i.test(ua);
};

/**
 * Check if device is tablet
 */
export const isTabletDevice = (): boolean => {
  if (!isBrowser) return false;
  const ua = getUserAgent();
  return /iPad|Android/i.test(ua) && !/Mobile/i.test(ua);
};

/**
 * Get viewport dimensions (web only)
 */
export const getViewportDimensions = (): { width: number; height: number } => {
  if (isBrowser) {
    return {
      width: window.innerWidth,
      height: window.innerHeight,
    };
  }
  return { width: 0, height: 0 };
};

/**
 * Copy text to clipboard (web compatible)
 */
export const copyToClipboard = async (text: string): Promise<boolean> => {
  if (isBrowser && navigator.clipboard) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (error) {
      console.error('Failed to copy to clipboard:', error);
      return false;
    }
  }
  return false;
};

/**
 * Open URL in new tab/window (web only)
 */
export const openInNewTab = (url: string): void => {
  if (isBrowser) {
    window.open(url, '_blank', 'noopener,noreferrer');
  }
};

/**
 * Scroll to top of page (web only)
 */
export const scrollToTop = (): void => {
  if (isBrowser) {
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }
};

/**
 * Check if prefers reduced motion (accessibility)
 */
export const prefersReducedMotion = (): boolean => {
  if (isBrowser) {
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }
  return false;
};

/**
 * Get system theme preference (dark/light)
 */
export const getSystemTheme = (): 'light' | 'dark' => {
  if (isBrowser) {
    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  return 'light';
};

