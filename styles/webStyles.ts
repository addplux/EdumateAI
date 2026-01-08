import { Platform, StyleSheet } from 'react-native';

/**
 * Web-specific style utilities and helpers
 */

/**
 * Get web-safe font family
 */
export const getWebFontFamily = (): string | undefined => {
  if (Platform.OS === 'web') {
    return '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif';
  }
  return undefined;
};

/**
 * Create web-optimized styles with proper font families
 */
export const createWebStyles = <T extends Record<string, any>>(
  styles: T
): T => {
  if (Platform.OS !== 'web') {
    return styles;
  }

  const webFontFamily = getWebFontFamily();
  const processedStyles: any = {};

  Object.keys(styles).forEach((key) => {
    const style = styles[key];
    if (style && typeof style === 'object') {
      processedStyles[key] = {
        ...style,
        ...(webFontFamily && !style.fontFamily && { fontFamily: webFontFamily }),
      };
    } else {
      processedStyles[key] = style;
    }
  });

  return processedStyles as T;
};

/**
 * Web-specific container styles
 */
export const webContainerStyles = StyleSheet.create({
  container: {
    ...(Platform.OS === 'web' && {
      maxWidth: 1200,
      marginLeft: 'auto',
      marginRight: 'auto',
      width: '100%',
    }),
  },
  fullWidth: {
    ...(Platform.OS === 'web' && {
      width: '100%',
    }),
  },
  centered: {
    ...(Platform.OS === 'web' && {
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
    }),
  },
});

/**
 * Web-specific input styles for better UX
 */
export const webInputStyles = StyleSheet.create({
  input: {
    ...(Platform.OS === 'web' && {
      outlineStyle: 'none',
      WebkitAppearance: 'none',
      MozAppearance: 'none',
    }),
  },
  inputFocus: {
    ...(Platform.OS === 'web' && {
      outlineWidth: 2,
      outlineColor: '#3b82f6',
      outlineStyle: 'solid',
    }),
  },
});

/**
 * Web-specific button styles
 */
export const webButtonStyles = StyleSheet.create({
  button: {
    ...(Platform.OS === 'web' && {
      cursor: 'pointer',
      userSelect: 'none',
      WebkitUserSelect: 'none',
      MozUserSelect: 'none',
    }),
  },
  buttonHover: {
    ...(Platform.OS === 'web' && {
      opacity: 0.9,
      transform: [{ scale: 0.98 }],
    }),
  },
  buttonDisabled: {
    ...(Platform.OS === 'web' && {
      cursor: 'not-allowed',
      opacity: 0.6,
    }),
  },
});

/**
 * Web-specific scroll styles
 */
export const webScrollStyles = StyleSheet.create({
  scrollView: {
    ...(Platform.OS === 'web' && {
      WebkitOverflowScrolling: 'touch',
      scrollBehavior: 'smooth',
    }),
  },
});

/**
 * Web-specific text selection styles
 */
export const webTextStyles = StyleSheet.create({
  selectable: {
    ...(Platform.OS === 'web' && {
      userSelect: 'text',
      WebkitUserSelect: 'text',
      MozUserSelect: 'text',
    }),
  },
  nonSelectable: {
    ...(Platform.OS === 'web' && {
      userSelect: 'none',
      WebkitUserSelect: 'none',
      MozUserSelect: 'none',
    }),
  },
});

