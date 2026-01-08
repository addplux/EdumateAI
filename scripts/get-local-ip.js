/**
 * Helper script to find your local IP address
 * Run with: node scripts/get-local-ip.js
 */

const os = require('os');

function getLocalIP() {
  const interfaces = os.networkInterfaces();
  
  // Common network interface names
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

const ip = getLocalIP();

if (ip) {
  console.log('\n🌐 Your local IP address:', ip);
  console.log('\n📝 Add this to your .env file:');
  console.log(`   EXPO_PUBLIC_API_URL=http://${ip}:8000\n`);
  console.log('💡 Make sure:');
  console.log('   1. Your phone and computer are on the same Wi-Fi network');
  console.log('   2. Your backend is running on port 8000');
  console.log('   3. Your firewall allows connections on port 8000\n');
} else {
  console.error('❌ Could not find local IP address');
  console.log('\n💡 Manual steps:');
  console.log('   Windows: Run "ipconfig" and look for IPv4 Address');
  console.log('   Mac/Linux: Run "ifconfig" and look for inet address');
  console.log('   Then add EXPO_PUBLIC_API_URL=http://YOUR_IP:8000 to .env\n');
}

