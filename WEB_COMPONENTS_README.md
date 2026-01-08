# Web-Compatible Components

This document describes the web-compatible components and utilities added to ensure the application works seamlessly on web browsers.

## Components

### Toast Notification Component

**Location:** `components/Toast.tsx`

A reusable toast notification component that works on both web and mobile platforms.

**Features:**
- Smooth animations (fade in/out, slide down)
- Multiple types: error, success, info, warning
- Auto-dismiss after configurable duration
- Manual close button
- Web-optimized positioning (centered on web, top on mobile)
- Responsive design

**Usage:**
```tsx
import Toast from '@/components/Toast';

<Toast
  visible={showToast}
  message="Your message here"
  type="error" // 'error' | 'success' | 'info' | 'warning'
  onClose={() => setShowToast(false)}
  duration={4000} // optional, default 4000ms
/>
```

### Toast Hook (Optional)

**Location:** `hooks/useToast.tsx`

A context provider for global toast notifications throughout the app.

**Usage:**
```tsx
import { ToastProvider, useToast } from '@/hooks/useToast';

// In your root layout
<ToastProvider>
  <App />
</ToastProvider>

// In any component
const { showToast, hideToast } = useToast();
showToast('Error message', 'error');
```

## Utilities

### Web Utilities

**Location:** `utils/webUtils.ts`

Helper functions for web-specific operations:

- `isWeb`: Check if running on web platform
- `isBrowser`: Check if running in actual browser
- `getUserAgent()`: Get browser user agent
- `isMobileDevice()`: Detect mobile devices
- `isTabletDevice()`: Detect tablets
- `getViewportDimensions()`: Get window dimensions
- `copyToClipboard(text)`: Copy text to clipboard
- `openInNewTab(url)`: Open URL in new tab
- `scrollToTop()`: Smooth scroll to top
- `prefersReducedMotion()`: Check accessibility preference
- `getSystemTheme()`: Get system theme (dark/light)

### Web Styles

**Location:** `styles/webStyles.ts`

Web-optimized style utilities:

- `getWebFontFamily()`: Get system font stack for web
- `createWebStyles()`: Create styles with web font families
- `webContainerStyles`: Container styles for web
- `webInputStyles`: Input styles with web focus states
- `webButtonStyles`: Button styles with hover states
- `webScrollStyles`: Scroll view styles
- `webTextStyles`: Text selection styles

## Integration

### Login Screen

The login screen has been updated to use the Toast component for web notifications:

- Invalid credentials show a red error toast
- Success messages show a green success toast
- Works seamlessly on both web and mobile
- Auto-dismisses after 4 seconds

### Platform Detection

The app uses `Platform.OS === 'web'` to detect web platform and provide appropriate UI/UX:

- Web: Toast notifications
- Mobile: Native Alert dialogs (can be overridden to use Toast)

## Browser Compatibility

All components are compatible with:
- Chrome/Edge (Chromium)
- Firefox
- Safari
- Mobile browsers (iOS Safari, Chrome Mobile)

## Best Practices

1. **Always check platform** when using web-specific features:
   ```tsx
   import { Platform } from 'react-native';
   if (Platform.OS === 'web') {
     // Web-specific code
   }
   ```

2. **Use Toast for notifications** on web instead of Alert:
   ```tsx
   if (Platform.OS === 'web') {
     showToast('Message', 'error');
   } else {
     Alert.alert('Error', 'Message');
   }
   ```

3. **Use web utilities** for browser-specific operations:
   ```tsx
   import { isBrowser, copyToClipboard } from '@/utils/webUtils';
   if (isBrowser) {
     await copyToClipboard(text);
   }
   ```

4. **Apply web styles** for better UX:
   ```tsx
   import { webInputStyles, webButtonStyles } from '@/styles/webStyles';
   // Merge with your styles
   ```

## Future Enhancements

Potential improvements:
- Toast queue system for multiple notifications
- Toast positioning options (top, bottom, left, right)
- Custom toast animations
- Toast action buttons
- Persistent toasts
- Toast history/stack

