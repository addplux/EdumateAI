/**
 * Connection Error Component
 * Shows when there are real-time connection issues
 */

import React from 'react';
import { View, Text, StyleSheet, TouchableOpacity } from 'react-native';
import { WifiOff, RefreshCw } from 'lucide-react-native';
import { useResponsive } from '../hooks/useResponsive';
import { COLORS, getResponsiveValue, getResponsiveFontSize } from '../styles/responsive';

interface ConnectionErrorProps {
  error: string;
  onRetry: () => void;
  isVisible: boolean;
}

export default function ConnectionError({ error, onRetry, isVisible }: ConnectionErrorProps) {
  const { isPhone } = useResponsive();

  if (!isVisible || !error) return null;

  return (
    <View style={[styles.container, { paddingHorizontal: getResponsiveValue(16, 20) }]}>
      <View style={styles.content}>
        <WifiOff size={getResponsiveValue(16, 20)} color={COLORS.error} />
        <View style={styles.textContainer}>
          <Text style={[styles.title, { fontSize: getResponsiveFontSize(12, 14) }]}>
            Connection Error
          </Text>
          <Text style={[styles.subtitle, { fontSize: getResponsiveFontSize(10, 12) }]}>
            {error}
          </Text>
        </View>
        <TouchableOpacity 
          style={[styles.retryButton, { padding: getResponsiveValue(8, 12) }]}
          onPress={onRetry}
        >
          <RefreshCw size={getResponsiveValue(14, 16)} color={COLORS.primary} />
        </TouchableOpacity>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    backgroundColor: COLORS.error + '15',
    borderBottomWidth: 1,
    borderBottomColor: COLORS.error + '30',
    paddingVertical: 8,
  },
  content: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  textContainer: {
    flex: 1,
  },
  title: {
    fontWeight: '600',
    color: COLORS.error,
    marginBottom: 2,
  },
  subtitle: {
    color: COLORS.gray600,
    lineHeight: 16,
  },
  retryButton: {
    backgroundColor: COLORS.primary + '15',
    borderRadius: 6,
    alignItems: 'center',
    justifyContent: 'center',
  },
});













