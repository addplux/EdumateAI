import { Platform } from 'react-native';
import Constants from 'expo-constants';
import { getAuthToken } from './auth';

/**
 * Get the API base URL based on the current environment
 * - Web: Uses localhost or environment variable
 * - Development (Expo Go): Uses the Expo dev server's hostname (from manifest)
 * - Android Emulator: Uses 10.0.2.2 (Android's special IP for host machine)
 * - Real Device: Uses the development machine's IP address
 */
function getBaseUrl(): string {
  // Check for environment variable first (for production builds)
  // This is the most reliable method
  const envUrl = process.env.EXPO_PUBLIC_API_URL;
  if (envUrl) {
    console.log(`🌐 Using API URL from environment variable: ${envUrl}`);
    return envUrl;
  }

  // Check expo config extra (for app.config.js/app.json configuration)
  // This is loaded from app.config.js which reads .env file
  if (Constants.expoConfig?.extra?.apiUrl) {
    const configUrl = Constants.expoConfig.extra.apiUrl;
    console.log(`🌐 Using API URL from expo config: ${configUrl}`);
    
    // If using tunnel mode and the URL is a local IP, try to detect tunnel
    // Tunnel mode URLs typically include expo.dev or exp.direct
    const expoConfig = Constants.expoConfig as any;
    const isTunnelMode = expoConfig?.host?.includes('exp.direct') || 
                         expoConfig?.host?.includes('expo.dev') ||
                         Constants.manifest?.hostUri?.includes('exp.direct') ||
                         Constants.manifest?.hostUri?.includes('expo.dev');
    
    if (isTunnelMode && configUrl.includes('192.168.')) {
      console.warn('⚠️ Tunnel mode detected but API URL is local IP. Backend might not be reachable through tunnel.');
      console.warn('💡 Solutions:');
      console.warn('   1. Use ngrok or similar service to tunnel backend: ngrok http 8000');
      console.warn('   2. Fix Windows Firewall to allow direct connection');
      console.warn('   3. Ensure phone and computer are on same network');
    }
    
    return configUrl;
  }

  // In Expo Go, try to use the dev server's hostname
  // SDK 54: Try both hostUri and debuggerHost
  if (__DEV__) {
    // Try hostUri first (older SDKs)
    if (Constants.expoConfig?.hostUri) {
      const hostUri = Constants.expoConfig.hostUri;
      const [host] = hostUri.split(':');
      if (host && host !== 'localhost' && host !== '127.0.0.1') {
        console.log(`🌐 Using API URL from hostUri: http://${host}:8000`);
        return `http://${host}:8000`;
      }
    }
    
    // Try debuggerHost (SDK 54+) - use type assertion since TypeScript doesn't know about it
    const expoConfig = Constants.expoConfig as any;
    if (expoConfig?.debuggerHost) {
      const debuggerHost = expoConfig.debuggerHost;
      const [host] = debuggerHost.split(':');
      if (host && host !== 'localhost' && host !== '127.0.0.1') {
        console.log(`🌐 Using API URL from debuggerHost: http://${host}:8000`);
        return `http://${host}:8000`;
      }
    }
    
    // Try manifest2 (SDK 54+)
    if (Constants.manifest2?.extra?.expoGo) {
      const expoGo = Constants.manifest2.extra.expoGo as any;
      if (expoGo?.debuggerHost) {
        const debuggerHost = expoGo.debuggerHost;
        const [host] = debuggerHost.split(':');
        if (host && host !== 'localhost' && host !== '127.0.0.1') {
          console.log(`🌐 Using API URL from manifest2: http://${host}:8000`);
          return `http://${host}:8000`;
        }
      }
    }
  }

  // Fallback: Android emulator uses special IP
  if (Platform.OS === 'android' && !Constants.isDevice) {
    console.log('🌐 Using Android emulator API URL: http://10.0.2.2:8000');
    return 'http://10.0.2.2:8000';
  }

  // Fallback: Web or iOS simulator uses localhost
  if (Platform.OS === 'web' || (Platform.OS === 'ios' && !Constants.isDevice)) {
    console.log('🌐 Using localhost API URL: http://localhost:8000');
    return 'http://localhost:8000';
  }

  // For real devices without detected host, warn and use localhost
  // This won't work, but at least the app won't crash
  console.warn('⚠️ Could not detect API URL for real device!');
  console.warn('💡 Solutions:');
  console.warn('   1. Set EXPO_PUBLIC_API_URL in .env file');
  console.warn('   2. Use tunnel mode: npm run tunnel');
  console.warn('   3. Start backend with --host 0.0.0.0 and ensure phone is on same network');
  console.warn('⚠️ Falling back to localhost (will not work on real devices)');
  return 'http://localhost:8000';
}

const BASE_URL = getBaseUrl();

console.log(`🌐 API Base URL: ${BASE_URL} (Platform: ${Platform.OS}, Device: ${Constants.isDevice ? 'Real' : 'Emulator'})`);

export async function apiFetch<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = await getAuthToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(init.headers as any),
  };
  if (token) headers.Authorization = `Bearer ${token}`;

  try {
    const url = `${BASE_URL}${path}`;
    console.log(`📡 API Request: ${init.method || 'GET'} ${url}`);
    
    const res = await fetch(url, { ...init, headers });
    
    if (!res.ok) {
      // Handle 401 Unauthorized - token expired or invalid
      if (res.status === 401) {
        console.warn('⚠️ Unauthorized (401) - Token may be expired or invalid');
        // Clear invalid token
        const { removeAuthToken } = await import('./auth');
        await removeAuthToken();
        
        // Don't throw for video progress endpoints - they can work without auth
        if (path.includes('/video-progress/')) {
          console.log('📹 Video progress request failed (401) - continuing without auth');
          return {} as T;
        }
      }
      
      // Handle 403 Forbidden - token exists but access denied
      if (res.status === 403) {
        console.warn('⚠️ Forbidden (403) - Token may be invalid or expired');
        // Clear invalid token
        const { removeAuthToken } = await import('./auth');
        await removeAuthToken();
        
        // Don't throw for video progress endpoints - they can work without auth
        if (path.includes('/video-progress/')) {
          console.log('📹 Video progress request failed (403) - continuing without auth');
          return {} as T;
        }
      }
      
      const text = await res.text().catch(() => '');
      const error = new Error(`${res.status} ${res.statusText} ${text}`.trim());
      console.error(`❌ API Error: ${url}`, error.message);
      throw error;
    }
    
    return (await res.json()) as T;
  } catch (error: any) {
    // Enhanced error logging
    if (error.message?.includes('Network request failed') || error.message?.includes('Failed to fetch')) {
      console.error(`❌ Network Error: Cannot connect to ${BASE_URL}. Make sure your backend is running and accessible.`);
      console.error('💡 Tip: Use "npm run tunnel" to start Expo with tunnel mode, or set EXPO_PUBLIC_API_URL in .env');
    }
    throw error;
  }
}

export { BASE_URL };














