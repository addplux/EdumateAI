import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { getAuthToken, setAuthToken as setStoredAuthToken, removeAuthToken } from '../app/utils/auth';
import { apiFetch } from '../app/utils/api';

interface User {
  id: string;
  username: string;
  full_name: string;
  email: string;
  avatar_url?: string;
  streak_days: number;
  total_study_time: number;
  daily_goal_minutes: number;
  difficulty_level: string;
}

interface AuthContextType {
  isAuthenticated: boolean;
  isLoading: boolean;
  user: User | null;
  signIn: (token: string) => void;
  signOut: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [user, setUser] = useState<User | null>(null);

  // Load user data
  const loadUserData = async () => {
    try {
      console.log('🔄 Loading user data...');
      
      // Add timeout to prevent hanging
      const timeoutPromise = new Promise((_, reject) => 
        setTimeout(() => reject(new Error('Request timeout')), 10000)
      );
      
      const data = await Promise.race([
        apiFetch('/api/v1/home/dashboard'),
        timeoutPromise
      ]) as any;
      
      console.log('📊 Dashboard data received:', data);
      
      if (data?.user) {
        const userData = {
          id: data.user.id,
          username: data.user.username,
          full_name: data.user.full_name,
          email: data.user.email || '',
          avatar_url: data.user.avatar_url,
          streak_days: data.user.streak_days || 0,
          total_study_time: data.user.total_study_time || 0,
          daily_goal_minutes: data.user.daily_goal_minutes || 30,
          difficulty_level: data.user.difficulty_level || 'Beginner'
        };
        console.log('👤 User data set:', userData);
        setUser(userData);
      } else {
        console.log('❌ No user data in response');
        setUser(null);
      }
    } catch (error: any) {
      console.error('❌ Error loading user data:', error);
      console.error('   Error details:', error.message);
      
      // Check if it's a network error (backend not reachable)
      const isNetworkError = error.message?.includes('Network request failed') || 
                            error.message?.includes('Failed to fetch') ||
                            error.message?.includes('timeout') ||
                            error.message?.includes('Network Error');
      
      if (isNetworkError) {
        console.warn('⚠️ Network error: Backend may not be reachable. User can still use the app.');
        console.warn('💡 Tip: Make sure backend is running and accessible. Check EXPO_DEVICE_TROUBLESHOOTING.md');
        // Don't set user data on network errors - let user proceed to login screen
        // The login screen will handle the connection error
        setUser(null);
        return;
      }
      
      // For authentication errors (403, 401), user is not authenticated
      if (error.message?.includes('403') || 
          error.message?.includes('401') || 
          error.message?.includes('Not authenticated')) {
        console.log('🔐 User not authenticated, clearing user data');
        setUser(null);
        return;
      }
      
      // For other errors, log but don't crash - allow app to continue
      console.warn('⚠️ Unexpected error loading user data, but allowing app to continue');
      setUser(null);
    }
  };

  // Check authentication on mount
  useEffect(() => {
    const checkAuth = async () => {
      const token = await getAuthToken();
      const authenticated = !!token;
      setIsAuthenticated(authenticated);
      
      if (authenticated) {
        await loadUserData();
      }
      
      setIsLoading(false);
    };

    checkAuth();
  }, []);

  const signIn = async (token: string) => {
    console.log('🔑 signIn called with token:', token ? `${token.substring(0, 20)}...` : 'null');
    
    try {
      await setStoredAuthToken(token);
      console.log('✅ Token stored successfully');
      
      setIsAuthenticated(true);
      console.log('✅ isAuthenticated set to true');
      
      // Load user data in background - don't block login
      // If this fails, user can still access the app
      try {
        console.log('🔄 Loading user data after sign in...');
        await Promise.race([
          loadUserData(),
          new Promise((_, reject) => setTimeout(() => reject(new Error('Timeout')), 5000))
        ]);
        console.log('✅ User data loaded successfully');
      } catch (error) {
        console.error('⚠️ Failed to load user data on sign in:', error);
        console.warn('⚠️ Continuing with login anyway - user can still access the app');
        // Don't throw - allow user to continue
      }
    } catch (error) {
      console.error('❌ Error in signIn:', error);
      throw error; // Re-throw storage errors
    }
  };

  const signOut = async () => {
    console.log('🚪 Signing out user...');
    console.log('Before signOut - isAuthenticated:', isAuthenticated);
    await removeAuthToken();
    setIsAuthenticated(false);
    setUser(null);
    console.log('After signOut - isAuthenticated should be false');
    console.log('✅ User signed out, should redirect to login');
  };

  const refreshUser = async () => {
    if (isAuthenticated) {
      await loadUserData();
    }
  };

  return (
    <AuthContext.Provider value={{ isAuthenticated, isLoading, user, signIn, signOut, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

