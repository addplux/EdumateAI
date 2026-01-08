/**
 * Expo Configuration
 * This file loads environment variables from .env file
 */

const fs = require('fs');
const path = require('path');

// Load .env file manually if it exists
function loadEnv() {
  const envPath = path.join(__dirname, '.env');
  if (fs.existsSync(envPath)) {
    console.log(`📄 Loading .env file from: ${envPath}`);
    const envFile = fs.readFileSync(envPath, 'utf8');
    const lines = envFile.split('\n');
    lines.forEach(line => {
      // Remove comments and trim
      const cleanLine = line.split('#')[0].trim();
      if (!cleanLine) return;
      
      // Match KEY=VALUE pattern
      const match = cleanLine.match(/^([^#=\s]+)\s*=\s*(.*)$/);
      if (match) {
        const key = match[1].trim();
        let value = match[2].trim();
        // Remove quotes if present
        value = value.replace(/^["']|["']$/g, '');
        process.env[key] = value;
        console.log(`   ✓ Loaded ${key}=${value}`);
      }
    });
  } else {
    console.log(`⚠️  .env file not found at: ${envPath}`);
  }
}

// Load environment variables
loadEnv();

// Get API URL from environment or use default
const apiUrl = process.env.EXPO_PUBLIC_API_URL || 'http://localhost:8000';

console.log(`🌐 Using API URL: ${apiUrl}`);

module.exports = {
  expo: {
    name: 'EduMate AI for Coding',
    slug: 'edumate-ai-coding',
    version: '1.0.0',
    orientation: 'portrait',
    icon: './assets/images/icon.png',
    scheme: 'edumate',
    userInterfaceStyle: 'automatic',
    newArchEnabled: true,
    description: 'Personalized AI tutor for coding education with adaptive learning and instant feedback',
    ios: {
      supportsTablet: true,
    },
    web: {
      bundler: 'metro',
      output: 'single',
      favicon: './assets/images/favicon.png',
    },
    updates: {
      enabled: false,
      checkAutomatically: 'NEVER',
      fallbackToCacheTimeout: 0,
    },
    plugins: [
      'expo-router',
      'expo-font',
      'expo-web-browser',
      'expo-video',
      'expo-secure-store',
    ],
    experiments: {
      typedRoutes: true,
    },
    extra: {
      apiUrl: apiUrl,
    },
  },
};

