# 🔧 SDK 54 Network Request Failed - Fix Guide

## Problem
After upgrading to SDK 54, you're seeing "Network request failed" errors when the app tries to connect to the backend API.

## Root Cause
SDK 54 changed how Expo exposes the dev server hostname. The API URL detection needed to be updated to work with the new SDK.

## ✅ Solutions Applied

### 1. **Updated API URL Detection**
- Enhanced `app/utils/api.ts` to work with SDK 54's new Constants API
- Added support for `debuggerHost` and `manifest2` (SDK 54+)
- Improved fallback logic for different environments

### 2. **Fixed Video Progress Tracker**
- Updated `utils/videoProgress.ts` to use the correct API utility
- Now uses the same URL detection as the rest of the app

### 3. **Better Error Logging**
- Added detailed logging to help identify URL detection issues
- Console will show which URL detection method is being used

## 🚀 Quick Fixes

### Option 1: Use Tunnel Mode (Recommended)
This works even if your phone and computer are on different networks:

```bash
npm run tunnel
```

Then scan the QR code. The app will automatically detect the correct API URL.

### Option 2: Set Environment Variable
Create a `.env` file in the root directory:

```env
EXPO_PUBLIC_API_URL=http://YOUR_COMPUTER_IP:8000
```

Replace `YOUR_COMPUTER_IP` with your computer's local IP address:
- **Windows**: Run `ipconfig` and look for "IPv4 Address"
- **Mac/Linux**: Run `ifconfig` and look for your Wi-Fi adapter's IP

Then restart Expo:
```bash
npm run tunnel
```

### Option 3: Start Backend with Correct Host
Make sure your backend is running and accessible:

```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The `--host 0.0.0.0` is important - it allows connections from other devices on your network.

## 🔍 Debugging

### Check API URL Detection
When you start the app, look for these log messages in the console:

```
🌐 Using API URL from environment: http://...
🌐 Using API URL from expo config: http://...
🌐 Using API URL from hostUri: http://...
🌐 Using API URL from debuggerHost: http://...
🌐 Using API URL from manifest2: http://...
🌐 API Base URL: http://... (Platform: android, Device: Real)
```

### Verify Backend is Running
1. Check if backend is running on port 8000
2. Open `http://localhost:8000/docs` in your browser (should show FastAPI docs)
3. Try accessing `http://YOUR_COMPUTER_IP:8000/docs` from your phone's browser

### Check Network Connectivity
1. Make sure phone and computer are on the same Wi-Fi network
2. Check firewall settings - Windows Firewall might be blocking port 8000
3. Try ping your computer's IP from your phone (if possible)

## 📝 What Changed in SDK 54

SDK 54 updated how Expo exposes dev server information:
- **Old**: Used `Constants.expoConfig.hostUri`
- **New**: Uses `Constants.expoConfig.debuggerHost` or `Constants.manifest2.extra.expoGo.debuggerHost`

The updated code now checks all these locations to ensure compatibility.

## 🎯 Next Steps

1. **Restart Expo** with tunnel mode:
   ```bash
   npm run tunnel
   ```

2. **Check the console logs** to see which URL is being used

3. **Verify backend is running** and accessible

4. **Test the app** - network errors should be resolved

## ⚠️ If Still Having Issues

1. **Clear Expo cache**:
   ```bash
   npx expo start -c
   ```

2. **Check backend logs** for incoming requests

3. **Verify CORS settings** in backend allow requests from Expo

4. **Check firewall** - allow Node.js and Python through firewall

5. **Use tunnel mode** - this bypasses most network issues

## 💡 Pro Tips

- **Always use tunnel mode** when testing on real devices
- **Keep backend running** in a separate terminal
- **Check logs** - the enhanced logging will show exactly what's happening
- **Use environment variables** for different environments (dev, staging, prod)

