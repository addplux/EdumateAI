import React, { useState } from 'react';
import { View, Text, StyleSheet, TextInput, TouchableOpacity, Alert, KeyboardAvoidingView, Platform, ScrollView } from 'react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { User, Lock, Mail, Eye, EyeOff, GraduationCap } from 'lucide-react-native';
import { useTheme } from '../../hooks/useTheme';
import { useAuth } from '../../hooks/useAuth';
import Toast from '../../components/Toast';
import { BASE_URL } from '../utils/api';

interface LoginResponse {
  access_token: string;
  token_type: string;
  user: {
    id: string;
    email: string;
    username: string;
    full_name: string;
  };
}

export default function LoginScreen() {
  const { colors } = useTheme();
  const { signIn } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [showPassword, setShowPassword] = useState(false);
  const [isRegisterMode, setIsRegisterMode] = useState(false);
  const [fullName, setFullName] = useState('');
  const [username, setUsername] = useState('');
  const [toast, setToast] = useState<{ message: string; type: 'error' | 'success' | 'info' | 'warning' } | null>(null);

  const showNotification = (message: string, type: 'error' | 'success' | 'info' | 'warning' = 'error') => {
    setToast({ message, type });
  };

  const handleLogin = async () => {
    if (!email || !password) {
      const message = 'Please fill in all fields';
      if (Platform.OS === 'web') {
        showNotification(message, 'error');
      } else {
        Alert.alert('Error', message);
      }
      return;
    }

    setIsLoading(true);
    console.log('🔐 Attempting login for:', email);
    console.log('🌐 Using API URL:', BASE_URL);
    
    try {
      const loginUrl = `${BASE_URL}/api/v1/auth/login`;
      console.log('📡 Making login request to:', loginUrl);
      
      const response = await fetch(loginUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: email.toLowerCase().trim(),
          password: password,
        }),
      });

      console.log('📥 Login response status:', response.status, response.statusText);

      if (response.ok) {
        try {
          const data: LoginResponse = await response.json();
          console.log('✅ Login response received:', { 
            hasToken: !!data.access_token,
            hasUser: !!data.user,
            userEmail: data.user?.email 
          });
          
          if (!data.access_token) {
            throw new Error('No access token received from server');
          }
          
          console.log('🔑 Calling signIn with token...');
          await signIn(data.access_token);
          console.log('✅ signIn completed');
          
          const successMessage = `Welcome back, ${data.user.full_name || data.user.username || data.user.email}!`;
          if (Platform.OS === 'web') {
            showNotification(successMessage, 'success');
          } else {
            Alert.alert('✅ Success', successMessage);
          }
          
          // Force a small delay to ensure state updates propagate
          setTimeout(() => {
            console.log('🔄 Login flow complete, navigation should happen automatically');
          }, 500);
        } catch (parseError: any) {
          console.error('❌ Error parsing login response:', parseError);
          const errorMessage = 'Login successful but failed to process response. Please try again.';
          if (Platform.OS === 'web') {
            showNotification(errorMessage, 'error');
          } else {
            Alert.alert('❌ Error', errorMessage);
          }
        }
      } else {
        // Handle error response - try to parse JSON, fallback to status text
        let errorMessage = 'Invalid email or password. Please check your credentials and try again.';
        try {
          const errorData = await response.json();
          console.error('❌ Login error response:', errorData);
          errorMessage = errorData.detail || errorData.message || errorMessage;
        } catch (parseError) {
          // If response is not JSON, use status text
          const text = await response.text().catch(() => '');
          console.error('❌ Login error (non-JSON):', response.status, response.statusText, text);
          errorMessage = text || response.statusText || errorMessage;
        }
        
        // Show notification on web, Alert on mobile
        if (Platform.OS === 'web') {
          showNotification(errorMessage, 'error');
        } else {
          Alert.alert('❌ Login Failed', errorMessage, [{ text: 'OK', style: 'default' }]);
        }
      }
    } catch (error: any) {
      console.error('❌ Login error (exception):', error);
      console.error('   Error message:', error.message);
      console.error('   Error stack:', error.stack);
      
      const errorMessage = error.message?.includes('Network request failed') || error.message?.includes('Failed to fetch')
        ? `Could not connect to server at ${BASE_URL}. Please check:\n1. Backend is running\n2. Phone and computer are on same network\n3. Firewall allows connections`
        : 'Could not connect to server. Please check your internet connection and try again.';
        
      if (Platform.OS === 'web') {
        showNotification(errorMessage, 'error');
      } else {
        Alert.alert('❌ Connection Error', errorMessage);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const handleRegister = async () => {
    if (!email || !password || !fullName || !username) {
      const message = 'Please fill in all fields';
      if (Platform.OS === 'web') {
        showNotification(message, 'error');
      } else {
        Alert.alert('Error', message);
      }
      return;
    }

    // Validate email format
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      const message = 'Please enter a valid email address';
      if (Platform.OS === 'web') {
        showNotification(message, 'error');
      } else {
        Alert.alert('Error', message);
      }
      return;
    }

    // Validate password length
    if (password.length < 6) {
      const message = 'Password must be at least 6 characters long';
      if (Platform.OS === 'web') {
        showNotification(message, 'error');
      } else {
        Alert.alert('Error', message);
      }
      return;
    }

    setIsLoading(true);
    try {
      console.log('Registering user:', { email, username, fullName });
      
      const response = await fetch(`${BASE_URL}/api/v1/auth/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: email.toLowerCase().trim(),
          password: password,
          username: username.toLowerCase().trim(),
          full_name: fullName.trim(),
          learning_goals: 'General learning',
          preferred_language: 'en',
          difficulty_level: 'beginner',
          learning_style: 'visual',
          daily_goal_minutes: 30,
        }),
      });

      if (response.ok) {
        try {
          const data: LoginResponse = await response.json();
          console.log('✅ Registration successful:', data);
          signIn(data.access_token);
          const successMessage = `Welcome, ${data.user.full_name || data.user.username}! Your account has been created.`;
          if (Platform.OS === 'web') {
            showNotification(successMessage, 'success');
            // Clear form after successful registration
            setTimeout(() => {
              setEmail('');
              setPassword('');
              setFullName('');
              setUsername('');
              setIsRegisterMode(false);
            }, 2000);
          } else {
            Alert.alert(
              '✅ Success', 
              successMessage,
              [
                {
                  text: 'OK',
                  onPress: () => {
                    // Clear form after successful registration
                    setEmail('');
                    setPassword('');
                    setFullName('');
                    setUsername('');
                    setIsRegisterMode(false);
                  }
                }
              ]
            );
          }
        } catch (parseError) {
          console.error('Error parsing registration response:', parseError);
          const errorMessage = 'Registration successful but failed to parse response. Please try logging in.';
          if (Platform.OS === 'web') {
            showNotification(errorMessage, 'warning');
          } else {
            Alert.alert('⚠️ Warning', errorMessage);
          }
        }
      } else {
        // Handle error response - try to parse JSON, fallback to status text
        let errorMessage = 'Could not create account. Please try again.';
        try {
          const contentType = response.headers.get('content-type');
          if (contentType && contentType.includes('application/json')) {
            const errorData = await response.json();
            errorMessage = errorData.detail || errorData.message || errorMessage;
            
            // Provide more helpful messages for common errors
            if (errorMessage.includes('Failed to save user to database')) {
              errorMessage = 'Database error: Unable to save user. Please check server configuration or try again later.';
            } else if (errorMessage.includes('already exists')) {
              errorMessage = 'An account with this email already exists. Please use a different email or try logging in.';
            } else if (errorMessage.includes('Database error')) {
              errorMessage = 'Database connection issue. Please contact support or try again later.';
            }
          } else {
            const text = await response.text();
            errorMessage = text || response.statusText || errorMessage;
          }
        } catch (parseError) {
          console.error('Error parsing error response:', parseError);
          errorMessage = response.statusText || errorMessage;
        }
        
        console.error('❌ Registration failed:', errorMessage, 'Status:', response.status);
        if (Platform.OS === 'web') {
          showNotification(errorMessage, 'error');
        } else {
          Alert.alert('❌ Registration Failed', errorMessage);
        }
      }
    } catch (error) {
      console.error('Registration error:', error);
      const errorMessage = 'Could not connect to server. Please check your internet connection and try again.';
      if (Platform.OS === 'web') {
        showNotification(errorMessage, 'error');
      } else {
        Alert.alert('❌ Connection Error', errorMessage);
      }
    } finally {
      setIsLoading(false);
    }
  };

  const dynamicStyles = createStyles(colors);

  return (
    <KeyboardAvoidingView 
      style={dynamicStyles.container}
      behavior={Platform.OS === 'ios' ? 'padding' : 'height'}
    >
      <Toast
        visible={!!toast}
        message={toast?.message || ''}
        type={toast?.type || 'error'}
        onClose={() => setToast(null)}
        duration={4000}
      />
      <ScrollView 
        style={dynamicStyles.scrollView}
        contentContainerStyle={dynamicStyles.scrollContent}
        showsVerticalScrollIndicator={false}
        keyboardShouldPersistTaps="handled"
      >
      <LinearGradient
        colors={[colors.primary, colors.primaryDark]}
        style={dynamicStyles.header}
      >
        <View style={dynamicStyles.logoContainer}>
          <GraduationCap size={60} color="#ffffff" />
          <Text style={dynamicStyles.appTitle}>EduLearn</Text>
          <Text style={dynamicStyles.appSubtitle}>Your Personal Learning Assistant</Text>
        </View>
      </LinearGradient>

      <View style={dynamicStyles.formContainer}>
        <Text style={dynamicStyles.welcomeText}>
          {isRegisterMode ? '🎓 Create Account' : '👋 Welcome Back'}
        </Text>
        <Text style={dynamicStyles.welcomeSubtext}>
          {isRegisterMode ? 'Join thousands of learners' : 'Sign in to continue learning'}
        </Text>

        {isRegisterMode && (
          <>
            <View style={dynamicStyles.inputContainer}>
              <User size={20} color={colors.textMuted} />
              <TextInput
                style={dynamicStyles.input}
                placeholder="Full Name"
                placeholderTextColor={colors.textMuted}
                value={fullName}
                onChangeText={setFullName}
                autoCapitalize="words"
              />
            </View>

            <View style={dynamicStyles.inputContainer}>
              <User size={20} color={colors.textMuted} />
              <TextInput
                style={dynamicStyles.input}
                placeholder="Username"
                placeholderTextColor={colors.textMuted}
                value={username}
                onChangeText={setUsername}
                autoCapitalize="none"
              />
            </View>
          </>
        )}

        <View style={dynamicStyles.inputContainer}>
          <Mail size={20} color={colors.textMuted} />
          <TextInput
            style={dynamicStyles.input}
            placeholder="Email"
            placeholderTextColor={colors.textMuted}
            value={email}
            onChangeText={setEmail}
            keyboardType="email-address"
            autoCapitalize="none"
            autoComplete="email"
          />
        </View>

        <View style={dynamicStyles.inputContainer}>
          <Lock size={20} color={colors.textMuted} />
          <TextInput
            style={dynamicStyles.input}
            placeholder="Password"
            placeholderTextColor={colors.textMuted}
            value={password}
            onChangeText={setPassword}
            secureTextEntry={!showPassword}
            autoCapitalize="none"
          />
          <TouchableOpacity onPress={() => setShowPassword(!showPassword)}>
            {showPassword ? (
              <EyeOff size={20} color={colors.textMuted} />
            ) : (
              <Eye size={20} color={colors.textMuted} />
            )}
          </TouchableOpacity>
        </View>

        {!isRegisterMode ? (
          <>
            <TouchableOpacity
              style={[dynamicStyles.loginButton, isLoading && dynamicStyles.loginButtonDisabled]}
              onPress={handleLogin}
              disabled={isLoading}
            >
              <LinearGradient
                colors={[colors.primary, colors.primaryDark]}
                style={dynamicStyles.loginButtonGradient}
              >
                <Text style={dynamicStyles.loginButtonText}>
                  {isLoading ? '⏳ Signing In...' : '🚀 Sign In'}
                </Text>
              </LinearGradient>
            </TouchableOpacity>

            <View style={dynamicStyles.dividerContainer}>
              <View style={dynamicStyles.dividerLine} />
              <Text style={dynamicStyles.dividerText}>OR</Text>
              <View style={dynamicStyles.dividerLine} />
            </View>

            <TouchableOpacity
              style={dynamicStyles.signUpButton}
              onPress={() => {
                setIsRegisterMode(true);
                // Clear password when switching to register
                setPassword('');
              }}
              disabled={isLoading}
              activeOpacity={0.7}
            >
              <Text style={dynamicStyles.signUpButtonText}>
                📝 Create New Account
              </Text>
            </TouchableOpacity>

            <TouchableOpacity
              style={dynamicStyles.switchModeButton}
              onPress={() => {
                setIsRegisterMode(true);
                setPassword('');
              }}
              activeOpacity={0.7}
            >
              <Text style={dynamicStyles.switchModeText}>
                New to EduLearn? Sign up for free
              </Text>
            </TouchableOpacity>
          </>
        ) : (
          <>
            <TouchableOpacity
              style={[dynamicStyles.loginButton, isLoading && dynamicStyles.loginButtonDisabled]}
              onPress={handleRegister}
              disabled={isLoading}
            >
              <LinearGradient
                colors={[colors.primary, colors.primaryDark]}
                style={dynamicStyles.loginButtonGradient}
              >
                <Text style={dynamicStyles.loginButtonText}>
                  {isLoading ? '⏳ Creating Account...' : '🎓 Create Account'}
                </Text>
              </LinearGradient>
            </TouchableOpacity>

            <TouchableOpacity
              style={dynamicStyles.switchModeButton}
              onPress={() => {
                setIsRegisterMode(false);
                // Clear form fields when switching back
                setFullName('');
                setUsername('');
              }}
              activeOpacity={0.7}
            >
              <Text style={dynamicStyles.switchModeText}>
                ← Already have an account? Sign In
              </Text>
            </TouchableOpacity>
          </>
        )}
      </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}

const createStyles = (colors: any) => StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: colors.background,
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    flexGrow: 1,
  },
  header: {
    paddingTop: 60,
    paddingBottom: 40,
    alignItems: 'center',
  },
  logoContainer: {
    alignItems: 'center',
  },
  appTitle: {
    fontSize: 32,
    fontWeight: '700',
    color: '#ffffff',
    marginTop: 16,
    marginBottom: 8,
  },
  appSubtitle: {
    fontSize: 16,
    color: '#e2e8f0',
  },
  formContainer: {
    paddingHorizontal: 24,
    paddingTop: 32,
    paddingBottom: 40,
  },
  welcomeText: {
    fontSize: 28,
    fontWeight: '700',
    color: colors.text,
    marginBottom: 8,
    textAlign: 'center',
  },
  welcomeSubtext: {
    fontSize: 16,
    color: colors.textSecondary,
    marginBottom: 32,
    textAlign: 'center',
  },
  inputContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: colors.surface,
    borderRadius: 12,
    paddingHorizontal: 16,
    paddingVertical: 16,
    marginBottom: 16,
    borderWidth: 1,
    borderColor: colors.border,
  },
  input: {
    flex: 1,
    fontSize: 16,
    color: colors.text,
    marginLeft: 12,
  },
  loginButton: {
    marginTop: 24,
    marginBottom: 16,
    borderRadius: 12,
    overflow: 'hidden',
  },
  loginButtonDisabled: {
    opacity: 0.6,
  },
  loginButtonGradient: {
    paddingVertical: 16,
    alignItems: 'center',
  },
  loginButtonText: {
    fontSize: 18,
    fontWeight: '600',
    color: '#ffffff',
  },
  switchModeButton: {
    alignItems: 'center',
    paddingVertical: 16,
    marginTop: 8,
  },
  switchModeText: {
    fontSize: 15,
    color: colors.textSecondary,
    fontWeight: '500',
  },
  dividerContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginVertical: 20,
  },
  dividerLine: {
    flex: 1,
    height: 1,
    backgroundColor: colors.border,
  },
  dividerText: {
    marginHorizontal: 16,
    fontSize: 14,
    color: colors.textMuted,
    fontWeight: '500',
  },
  signUpButton: {
    marginTop: 8,
    marginBottom: 16,
    borderRadius: 12,
    paddingVertical: 16,
    alignItems: 'center',
    backgroundColor: colors.surface,
    borderWidth: 2,
    borderColor: colors.primary,
  },
  signUpButtonText: {
    fontSize: 18,
    fontWeight: '600',
    color: colors.primary,
  },
});
