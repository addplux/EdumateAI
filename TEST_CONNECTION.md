# 🔍 Test Backend Connection

## Quick Test Steps

### 1. Test from Your Phone's Browser

**This will tell us if your phone can reach the backend at all.**

1. Make sure your phone and computer are on the **same Wi-Fi network**
2. On your phone, open a browser (Chrome, Safari, etc.)
3. Go to: `http://192.168.8.101:8000/health`
4. You should see: `{"status":"healthy","message":"Learning App Backend is running"...}`

**If this doesn't work:**
- Phone and computer are on different networks
- Windows Firewall is blocking connections
- Router is blocking device-to-device communication

**If this works:**
- The backend is reachable
- The issue is with how the app is connecting

---

### 2. Test from Computer (Verify Backend is Running)

```bash
# Test locally
curl http://localhost:8000/health

# Test from network IP
curl http://192.168.8.101:8000/health
```

Both should return: `{"status":"healthy"...}`

---

### 3. Check Network Connection

**On Computer:**
```bash
ipconfig
```
Note your IPv4 Address (should be `192.168.8.101`)

**On Phone:**
- Settings → Wi-Fi → Tap connected network
- Check IP address (should be like `192.168.8.xxx`)
- If it starts with different numbers (like `192.168.1.xxx`), you're on a different network!

---

## 🔧 Solutions Based on Test Results

### If Phone Browser Test FAILS:

**Option A: Use Tunnel Mode** (Bypasses network issues)
```bash
npm run tunnel
```
Then in your phone's browser, try: `http://YOUR_COMPUTER_IP:8000/health`
Still won't work? That's fine - tunnel mode only helps Expo connect, not direct HTTP.

**Option B: Fix Firewall** (Requires Admin)
```powershell
# Run PowerShell as Administrator
netsh advfirewall firewall add rule name="Backend API Port 8000" dir=in action=allow protocol=TCP localport=8000
```

**Option C: Connect Phone and Computer to Same Network**
- Make sure both are on the same Wi-Fi
- Disable mobile data on phone temporarily
- Check Wi-Fi settings on both devices

### If Phone Browser Test WORKS:

The backend is reachable! The issue is with the app configuration.

**Solution:** Restart Expo and the app should work:
```bash
# Stop Expo (Ctrl+C)
npx expo start --clear
```

---

## 🎯 Quick Fix: Use ngrok or Similar Tunnel Service

If nothing else works, we can set up a public tunnel for your backend:

1. Install ngrok: https://ngrok.com/download
2. Start backend
3. In another terminal:
   ```bash
   ngrok http 8000
   ```
4. Copy the HTTPS URL (like `https://abc123.ngrok.io`)
5. Update `.env`:
   ```env
   EXPO_PUBLIC_API_URL=https://abc123.ngrok.io
   ```
6. Restart Expo

This makes your backend publicly accessible (temporary, for development only!)

