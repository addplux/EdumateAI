# Mobile Device Setup Guide

When running Expo on a physical mobile device, you need to configure the API URL to point to your computer's IP address instead of `localhost`.

## Quick Setup

### Step 1: Find Your Computer's IP Address

**Windows:**
```bash
ipconfig
```
Look for "IPv4 Address" under your active network adapter (usually Wi-Fi or Ethernet). It will look like `192.168.x.x`.

**Mac/Linux:**
```bash
ifconfig
# or
ip addr
```
Look for "inet" address under your active network adapter.

### Step 2: Create `.env` File

Create a `.env` file in the project root (same folder as `package.json`) with:

```env
EXPO_PUBLIC_API_URL=http://YOUR_IP_ADDRESS:8000
```

**Example:**
```env
EXPO_PUBLIC_API_URL=http://192.168.8.102:8000
```

### Step 3: Verify Backend is Running

Make sure your backend is running and accessible:
```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The `--host 0.0.0.0` is important - it allows connections from other devices on your network.

### Step 4: Restart Expo (IMPORTANT!)

After creating/updating `.env`, you **MUST** restart Expo completely:

1. **Stop Expo** (Press `Ctrl+C` in the terminal where Expo is running)
2. **Clear Expo cache** (optional but recommended for first setup):
   ```bash
   npx expo start --clear
   ```
3. **Or just restart normally**:
   ```bash
   npm start
   ```

When Expo starts, you should see in the logs:
```
🌐 Using API URL: http://192.168.8.102:8000
```

**Alternative: Tunnel Mode** (works without same network):
```bash
npm run tunnel
```

**Note:** Tunnel mode is slower but more reliable across different networks.

### Step 5: Connect Your Phone

1. Make sure your phone and computer are on the **same Wi-Fi network**
2. Scan the QR code from Expo CLI with your phone's camera (iOS) or Expo Go app (Android)
3. The app should now connect to your backend!

## Alternative: Tunnel Mode

If you're having network issues, you can use Expo's tunnel mode (works even if devices are on different networks):

```bash
npm run tunnel
```

**Note:** Tunnel mode is slower but more reliable across different networks.

## Troubleshooting

### "Could not connect to server" error

1. **Check IP address:** Make sure you're using the correct IP from `ipconfig`/`ifconfig`
2. **Check firewall:** Your Windows Firewall might be blocking port 8000
   - Go to Windows Defender Firewall → Allow an app through firewall
   - Make sure Python is allowed
   - Or temporarily disable firewall for testing
3. **Check network:** Ensure phone and computer are on the same Wi-Fi
4. **Check backend:** Verify backend is running with `--host 0.0.0.0`
5. **Test connection:** Try accessing `http://YOUR_IP:8000/health` from your phone's browser

### Network not working?

Use tunnel mode instead:
```bash
npm run tunnel
```

### Still having issues?

Check the console logs in Expo CLI - it will show which API URL it's trying to use. Look for:
```
🌐 API Base URL: http://...
```

## Quick Reference

| Device Type | API URL Pattern |
|------------|----------------|
| Web browser | `http://localhost:8000` |
| iOS Simulator | `http://localhost:8000` |
| Android Emulator | `http://10.0.2.2:8000` |
| Real Device (Same Network) | `http://YOUR_LOCAL_IP:8000` |
| Real Device (Tunnel Mode) | Uses tunnel URL automatically |

