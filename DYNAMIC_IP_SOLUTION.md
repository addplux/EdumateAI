# 🔧 Solution for Dynamic IP Address Changes

If your IP address changes frequently (which is common with DHCP), here are solutions to avoid connection errors.

## ✅ Solution 1: Auto-Detection Script (Recommended)

I've created a script that automatically detects and updates your IP address:

### Usage

**Before starting Expo:**
```bash
npm run update-ip
npm start
```

**Or use the combined command:**
```bash
npm run start:auto
```

This will automatically:
1. Detect your current IP address
2. Update the `.env` file
3. Start Expo

### How it works

The script (`scripts/update-api-ip.js`) automatically:
- Detects your current local IP address
- Updates the `.env` file with the new IP
- Prints the new API URL so you can verify

## ✅ Solution 2: Use Tunnel Mode (Always Works)

Tunnel mode works regardless of IP changes, but it's slower:

```bash
npm run tunnel
```

**Pros:**
- ✅ Works even if IP changes
- ✅ Works across different networks
- ✅ No configuration needed

**Cons:**
- ⚠️ Slower than LAN connection
- ⚠️ Requires internet connection

## ✅ Solution 3: Static IP Address (Most Reliable)

Configure your router to assign a static IP to your computer:

1. **Find your computer's MAC address:**
   ```bash
   # Windows
   ipconfig /all
   # Look for "Physical Address" under your network adapter
   
   # Mac/Linux
   ifconfig
   # Look for "ether" or "HWaddr"
   ```

2. **Configure router:**
   - Log into your router admin panel (usually `192.168.1.1` or `192.168.0.1`)
   - Go to DHCP/Network settings
   - Find "DHCP Reservation" or "Static IP Assignment"
   - Add your computer's MAC address with a fixed IP (e.g., `192.168.8.100`)
   - Save and restart your router

3. **Update .env once:**
   ```env
   EXPO_PUBLIC_API_URL=http://192.168.8.100:8000
   ```

## 🔄 Quick Commands Reference

| Command | Description |
|---------|-------------|
| `npm run update-ip` | Update IP in .env file |
| `npm run start:auto` | Update IP then start Expo |
| `npm run start:clear` | Update IP then start Expo with cache clear |
| `npm run tunnel` | Start Expo in tunnel mode (no IP needed) |

## 💡 Recommended Workflow

**For daily development:**

1. **Option A (Auto-detect):** 
   ```bash
   npm run start:auto
   ```

2. **Option B (Manual once):**
   ```bash
   npm run update-ip
   # Check the output, then:
   npm start
   ```

3. **Option C (Tunnel - no IP worries):**
   ```bash
   npm run tunnel
   ```

## 🐛 Troubleshooting

### IP keeps changing

1. **Use tunnel mode** (easiest solution)
2. **Set static IP** on your router (best long-term solution)
3. **Run update-ip script** before each development session

### Script can't detect IP

The script looks for your active network interface. If it fails:

1. **Find IP manually:**
   ```bash
   ipconfig  # Windows
   ifconfig  # Mac/Linux
   ```

2. **Update .env manually:**
   ```env
   EXPO_PUBLIC_API_URL=http://YOUR_IP:8000
   ```

### Still having connection issues?

1. Check if backend is running: `http://YOUR_IP:8000/health`
2. Check firewall settings (Windows Defender might block port 8000)
3. Verify phone and computer are on same Wi-Fi network
4. Try tunnel mode as a test

## 📝 Notes

- The `.env` file is in `.gitignore` (won't be committed to git)
- The `update-ip` script is safe to run multiple times
- Tunnel mode works best for testing but LAN is faster for development
- Static IP is the best solution if you have router access

