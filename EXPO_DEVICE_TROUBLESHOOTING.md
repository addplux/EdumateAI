# 🔧 Expo Device Connection Troubleshooting

## Problem: "Something went wrong" when scanning QR code

If your app shows "Something went wrong" when you scan the QR code on your phone, here are the most common causes and solutions:

## ✅ Quick Fixes

### 1. **Use Tunnel Mode** (Recommended)
This is the easiest solution and works even if your phone and computer are on different networks:

```bash
npm run tunnel
```

Then scan the QR code that appears. Tunnel mode creates a secure connection that works from anywhere.

### 2. **Check Backend Server is Running**
Make sure your Python backend is running on port 8000:

```bash
cd backend
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The `--host 0.0.0.0` is important - it allows connections from other devices on your network.

### 3. **Check Network Connection**
- Make sure your phone and computer are on the same Wi-Fi network
- Try restarting both the Expo server and your phone's Wi-Fi
- Some public Wi-Fi networks block device-to-device connections

### 4. **Set API URL Manually** (Advanced)
If automatic detection doesn't work, you can set the API URL manually:

1. Create a `.env` file in the root directory:
```
EXPO_PUBLIC_API_URL=http://YOUR_COMPUTER_IP:8000
```

2. Find your computer's IP address:
   - **Windows**: Run `ipconfig` and look for "IPv4 Address"
   - **Mac/Linux**: Run `ifconfig` and look for "inet" under your Wi-Fi adapter

3. Replace `YOUR_COMPUTER_IP` with your actual IP (e.g., `http://192.168.1.100:8000`)

4. Restart the Expo server:
```bash
npm run tunnel
```

## 🔍 Debugging Steps

### Check Expo Logs
Look at the terminal where you ran `npm run tunnel`. You should see:
- The API Base URL being used
- Any network errors
- Connection status

### Check Backend Logs
Look at your backend terminal. You should see:
- Incoming API requests
- Any errors or connection issues

### Check Phone Logs
1. Open Expo Go on your phone
2. Shake your device (or press the menu button)
3. Select "Show Dev Menu"
4. Select "Show Element Inspector" or "Debug Remote JS"
5. Check the console for errors

## 🐛 Common Errors

### "Network request failed"
**Cause**: Phone can't reach the backend server
**Solution**: 
- Use tunnel mode (`npm run tunnel`)
- Check firewall settings on your computer
- Make sure backend is running with `--host 0.0.0.0`

### "Cannot connect to localhost"
**Cause**: Using localhost URL on real device
**Solution**: The app now automatically detects the correct URL, but if it doesn't work:
- Use tunnel mode
- Set `EXPO_PUBLIC_API_URL` in `.env` file

### "404 Not Found" or "500 Internal Server Error"
**Cause**: Backend endpoint doesn't exist or has an error
**Solution**: 
- Check backend logs for errors
- Verify backend is running and accessible
- Check backend API endpoints match what the app expects

### App loads but shows login screen and can't login
**Cause**: Backend is running but API calls are failing
**Solution**:
- Check backend is running on port 8000
- Check backend CORS settings allow requests from Expo
- Check backend logs for authentication errors

## ✅ Verification Checklist

- [ ] Backend server is running (`python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000`)
- [ ] Expo server is running (`npm run tunnel`)
- [ ] Phone and computer are on the same Wi-Fi network (or using tunnel mode)
- [ ] Firewall allows connections on port 8000
- [ ] Backend CORS settings allow requests from Expo
- [ ] No errors in Expo terminal
- [ ] No errors in backend terminal
- [ ] Expo Go app is up to date

## 🚀 Best Practices

1. **Always use tunnel mode** when testing on real devices
2. **Keep backend running** in a separate terminal
3. **Check logs** when something goes wrong
4. **Restart both servers** if you make configuration changes
5. **Clear Expo cache** if you have persistent issues: `npx expo start -c`

## 💡 Still Having Issues?

If you're still experiencing problems:

1. Check the ErrorBoundary component - it should show detailed error messages in development mode
2. Look at the console logs in Expo Go's dev menu
3. Check the network tab in Expo Go's dev menu to see if API requests are being made
4. Verify your backend is accessible by opening `http://YOUR_IP:8000/docs` in your phone's browser
5. Try accessing the backend from your phone's browser to verify connectivity

## 📝 Notes

- The app now automatically detects the correct API URL based on your environment
- Error boundaries have been added to catch and display errors gracefully
- All API calls now use a centralized configuration
- Network errors are logged with helpful tips

