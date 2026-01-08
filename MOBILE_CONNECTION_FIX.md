# 🔧 Fix Mobile Connection Issue

## Problem
Your mobile device cannot reach the backend at `192.168.8.101:8000` because **Windows Firewall is blocking incoming connections** from other devices.

## ✅ Solution 1: Use Tunnel Mode (EASIEST - Recommended)

Tunnel mode bypasses firewall completely and works even if devices are on different networks!

### Steps:
1. **Stop Expo** (Ctrl+C in terminal)

2. **Start with tunnel mode**:
   ```bash
   npm run tunnel
   ```

3. **Wait for QR code** to appear (takes 10-30 seconds)

4. **Scan QR code** with Expo Go app

5. **Try logging in again** - it should work!

**Why this works:** Tunnel mode routes connections through Expo's servers, bypassing your local firewall.

---

## ✅ Solution 2: Fix Windows Firewall (Alternative)

If you want to use direct connection instead of tunnel:

### Steps:

1. **Open PowerShell as Administrator**:
   - Press `Windows Key`
   - Type `PowerShell`
   - Right-click "Windows PowerShell"
   - Select "Run as administrator"

2. **Add firewall rule**:
   ```powershell
   netsh advfirewall firewall add rule name="Backend API Port 8000" dir=in action=allow protocol=TCP localport=8000
   ```

3. **Verify rule was added**:
   ```powershell
   netsh advfirewall firewall show rule name="Backend API Port 8000"
   ```

4. **Restart Expo**:
   ```bash
   npx expo start --clear
   ```

5. **Try logging in** from your phone

---

## ✅ Solution 3: Temporarily Disable Firewall (Quick Test)

**Only for testing! Don't leave it disabled permanently!**

1. **Open Windows Defender Firewall**
   - Press `Windows Key`
   - Type "Firewall"
   - Click "Windows Defender Firewall"

2. **Turn off firewall** (temporarily)
   - Click "Turn Windows Defender Firewall on or off"
   - Turn off for Private network
   - Click OK

3. **Test login** from your phone

4. **Re-enable firewall** after testing

---

## 🎯 Quick Fix Summary

**Fastest solution:** Use tunnel mode!
```bash
npm run tunnel
```

**Permanent solution:** Add firewall rule (requires admin):
```powershell
# Run as Administrator
netsh advfirewall firewall add rule name="Backend API Port 8000" dir=in action=allow protocol=TCP localport=8000
```

---

## ✅ Verification

After fixing, when you try to log in, you should see:
```
✅ Login response received: { hasToken: true, hasUser: true, ... }
🔑 Calling signIn with token...
✅ Token stored successfully
✅ isAuthenticated set to true
```

**No more "Network request failed" errors!**

