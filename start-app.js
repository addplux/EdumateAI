/**
 * Workaround script to start the app without Node.js compatibility issues
 */

const { spawn } = require('child_process');
const path = require('path');

console.log('🚀 Starting EduMate AI Coding Platform...');
console.log('📱 This will open the web version to avoid Node.js compatibility issues');

// Start the web version
const expoProcess = spawn('npx', ['expo', 'start', '--web'], {
  cwd: process.cwd(),
  stdio: 'inherit',
  shell: true
});

expoProcess.on('error', (error) => {
  console.error('❌ Error starting Expo:', error);
});

expoProcess.on('close', (code) => {
  console.log(`📱 Expo process exited with code ${code}`);
});

// Handle process termination
process.on('SIGINT', () => {
  console.log('\n🛑 Stopping Expo...');
  expoProcess.kill('SIGINT');
  process.exit(0);
});

process.on('SIGTERM', () => {
  console.log('\n🛑 Stopping Expo...');
  expoProcess.kill('SIGTERM');
  process.exit(0);
});













