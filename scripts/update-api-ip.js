/**
 * Auto-update API IP address in .env file
 * Detects current local IP and updates .env automatically
 * 
 * Usage:
 *   node scripts/update-api-ip.js
 * 
 * Or add to package.json scripts:
 *   "update-ip": "node scripts/update-api-ip.js"
 */

const fs = require('fs');
const path = require('path');
const os = require('os');

function getLocalIP() {
  const interfaces = os.networkInterfaces();
  
  // Common network interface names (in priority order)
  const preferredOrder = [
    'Wi-Fi', 'WiFi', 'Ethernet', 'en0', 'eth0', 'wlan0'
  ];
  
  // Try preferred interfaces first
  for (const name of preferredOrder) {
    const iface = interfaces[name];
    if (iface) {
      for (const addr of iface) {
        if (addr.family === 'IPv4' && !addr.internal) {
          return addr.address;
        }
      }
    }
  }
  
  // Fallback: find any non-internal IPv4 address
  for (const name of Object.keys(interfaces)) {
    const iface = interfaces[name];
    for (const addr of iface) {
      if (addr.family === 'IPv4' && !addr.internal) {
        return addr.address;
      }
    }
  }
  
  return null;
}

function updateEnvFile(newIP) {
  const envPath = path.join(__dirname, '..', '.env');
  const apiUrl = `http://${newIP}:8000`;
  
  let envContent = '';
  let updated = false;
  
  // Read existing .env file if it exists
  if (fs.existsSync(envPath)) {
    envContent = fs.readFileSync(envPath, 'utf8');
    
    // Check if EXPO_PUBLIC_API_URL already exists
    const lines = envContent.split('\n');
    const updatedLines = lines.map(line => {
      if (line.startsWith('EXPO_PUBLIC_API_URL=')) {
        updated = true;
        return `EXPO_PUBLIC_API_URL=${apiUrl}`;
      }
      return line;
    });
    
    if (updated) {
      envContent = updatedLines.join('\n');
    } else {
      // Add new line if it doesn't exist
      envContent += `\nEXPO_PUBLIC_API_URL=${apiUrl}\n`;
    }
  } else {
    // Create new .env file
    envContent = `EXPO_PUBLIC_API_URL=${apiUrl}\n`;
  }
  
  // Write back to file
  fs.writeFileSync(envPath, envContent, 'utf8');
  return apiUrl;
}

// Main execution
const ip = getLocalIP();

if (ip) {
  const apiUrl = updateEnvFile(ip);
  console.log('\n✅ API IP updated successfully!');
  console.log(`   New IP: ${ip}`);
  console.log(`   API URL: ${apiUrl}`);
  console.log('\n💡 Next steps:');
  console.log('   1. Restart Expo: npm start (or npx expo start --clear)');
  console.log('   2. The app will now use the updated IP address\n');
} else {
  console.error('❌ Could not detect local IP address');
  console.log('\n💡 Manual steps:');
  console.log('   Windows: Run "ipconfig" and look for IPv4 Address');
  console.log('   Mac/Linux: Run "ifconfig" and look for inet address');
  console.log('   Then manually update .env with: EXPO_PUBLIC_API_URL=http://YOUR_IP:8000\n');
  process.exit(1);
}

