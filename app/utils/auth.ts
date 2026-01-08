import { Platform } from 'react-native';
import AsyncStorage from '@react-native-async-storage/async-storage';

// Conditionally import SecureStore (only available on native platforms)
let SecureStore: any = null;
if (Platform.OS !== 'web') {
  try {
    SecureStore = require('expo-secure-store');
  } catch (error) {
    console.warn('expo-secure-store not available, using AsyncStorage fallback');
  }
}

const TOKEN_KEY = 'auth_token';

// In-memory cache for faster access
let _token: string | null = null;

/**
 * Set authentication token with persistent storage
 */
export async function setAuthToken(token: string): Promise<void> {
  _token = token;
  
  try {
    if (Platform.OS === 'web') {
      // Web: Use localStorage
      if (typeof window !== 'undefined') {
        window.localStorage.setItem(TOKEN_KEY, token);
      }
    } else {
      // Native: Use SecureStore for sensitive data if available, fallback to AsyncStorage
      if (SecureStore) {
        try {
          await SecureStore.setItemAsync(TOKEN_KEY, token);
        } catch (error) {
          // Fallback to AsyncStorage if SecureStore fails
          await AsyncStorage.setItem(TOKEN_KEY, token);
        }
      } else {
        await AsyncStorage.setItem(TOKEN_KEY, token);
      }
    }
  } catch (error) {
    console.error('Error storing auth token:', error);
    // Fallback to AsyncStorage if SecureStore fails
    try {
      await AsyncStorage.setItem(TOKEN_KEY, token);
    } catch (fallbackError) {
      console.error('Error storing auth token in AsyncStorage:', fallbackError);
    }
  }
}

/**
 * Get authentication token from persistent storage
 */
export async function getAuthToken(): Promise<string | null> {
  // Return cached token if available
  if (_token) {
    return _token;
  }
  
  try {
    let token: string | null = null;
    
    if (Platform.OS === 'web') {
      // Web: Use localStorage
      if (typeof window !== 'undefined') {
        token = window.localStorage.getItem(TOKEN_KEY);
      }
    } else {
      // Native: Try SecureStore first if available, fallback to AsyncStorage
      if (SecureStore) {
        try {
          token = await SecureStore.getItemAsync(TOKEN_KEY);
        } catch (error) {
          // Fallback to AsyncStorage
          token = await AsyncStorage.getItem(TOKEN_KEY);
        }
      } else {
        token = await AsyncStorage.getItem(TOKEN_KEY);
      }
    }
    
    // Cache the token
    _token = token;
    return token;
  } catch (error) {
    console.error('Error retrieving auth token:', error);
    return null;
  }
}

/**
 * Synchronous getter for token (uses cached value)
 * Use this when you need immediate access and can't await
 */
export function getAuthTokenSync(): string | null {
  return _token;
}

/**
 * Remove authentication token
 */
export async function removeAuthToken(): Promise<void> {
  _token = null;
  
  try {
    if (Platform.OS === 'web') {
      if (typeof window !== 'undefined') {
        window.localStorage.removeItem(TOKEN_KEY);
      }
    } else {
      if (SecureStore) {
        try {
          await SecureStore.deleteItemAsync(TOKEN_KEY);
        } catch (error) {
          await AsyncStorage.removeItem(TOKEN_KEY);
        }
      } else {
        await AsyncStorage.removeItem(TOKEN_KEY);
      }
    }
  } catch (error) {
    console.error('Error removing auth token:', error);
  }
}




















