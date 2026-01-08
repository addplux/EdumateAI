import { Stack } from 'expo-router';
import { StatusBar } from 'expo-status-bar';
import { Platform, View, ActivityIndicator, StyleSheet } from 'react-native';
import { useFrameworkReady } from '@/hooks/useFrameworkReady';
import { ThemeProvider } from '@/hooks/useTheme';
import { AuthProvider, useAuth } from '@/hooks/useAuth';
import LoginScreen from '@/app/auth/login';
import { responsiveStyles } from '../styles/responsive';
import { ErrorBoundary } from '@/components/ErrorBoundary';

function AppContent() {
  const { isAuthenticated, isLoading } = useAuth();

  console.log('🔄 AppContent render - isAuthenticated:', isAuthenticated, 'isLoading:', isLoading);

  // Show loading state while checking auth
  if (isLoading) {
    console.log('⏳ App is loading...');
    return (
      <View style={styles.loadingContainer}>
        <ActivityIndicator size="large" color="#007AFF" />
      </View>
    );
  }

  console.log(isAuthenticated ? '🏠 Showing main app (tabs)' : '🔐 Showing login screen');

  return (
    <>
      {/* Authentication bypassed for development - always show main app */}
      {true ? (
        <Stack
          screenOptions={{
            headerShown: false,
            contentStyle: responsiveStyles.safeArea,
          }}
        >
          <Stack.Screen name="(tabs)" options={{ headerShown: false }} />
          <Stack.Screen name="+not-found" />
        </Stack>
      ) : (
        <LoginScreen />
      )}
      <StatusBar
        style="auto"
        backgroundColor="transparent"
        translucent={Platform.OS === 'android'}
      />
    </>
  );
}

export default function RootLayout() {
  useFrameworkReady();

  return (
    <ErrorBoundary>
      <ThemeProvider>
        <ErrorBoundary>
          <AuthProvider>
            <ErrorBoundary>
              <AppContent />
            </ErrorBoundary>
          </AuthProvider>
        </ErrorBoundary>
      </ThemeProvider>
    </ErrorBoundary>
  );
}

const styles = StyleSheet.create({
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#ffffff',
  },
});
