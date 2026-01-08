# 🔥 Windows Firewall Fix for Mobile Connection

## Problem
Your backend is running, but Windows Firewall is **blocking incoming connections** on port 8000 from your mobile device.

## ✅ Quick Fix (Run as Administrator)

### Option 1: PowerShell Command (Recommended)

1. **Open PowerShell as Administrator:**
   - Press `Win + X`
   - Select "Windows PowerShell (Admin)" or "Terminal (Admin)"

2. **Run this command:**
   ```powershell
   netsh advfirewall firewall add rule name="Backend API Port 8000" dir=in action=allow protocol=TCP localport=8000
   ```

3. **Verify the rule was created:**
   ```powershell
   netsh advfirewall firewall show rule name="Backend API Port 8000"
   ```

### Option 2: GUI Method

1. **Open Windows Defender Firewall:**
   - Press `Win + R`
   - Type: `firewall.cpl` and press Enter

2. **Click "Advanced settings"** (on the left side)

3. **Click "Inbound Rules"** → **"New Rule..."**

4. **Select "Port"** → Click **Next**

5. **Select "TCP"** → Enter port **8000** → Click **Next**

6. **Select "Allow the connection"** → Click **Next**

7. **Check all three profiles** (Domain, Private, Public) → Click **Next**

8. **Name it:** `Backend API Port 8000` → Click **Finish**

### Option 3: Allow Python Through Firewall

1. **Open Windows Defender Firewall** → **"Allow an app or feature through Windows Defender Firewall"**

2. **Click "Change settings"** → **"Allow another app"**

3. **Browse** and find your Python executable (usually `C:\Users\YourName\AppData\Local\Programs\Python\Python3xx\python.exe`)

4. **Check both "Private" and "Public"** → Click **OK**

## 🔍 Verify the Fix

After adding the firewall rule, test the connection:

```powershell
# This should now return "True"
Test-NetConnection -ComputerName 192.168.8.102 -Port 8000 -InformationLevel Quiet
```

Or test from your phone's browser:
1. Open browser on your phone
2. Go to: `http://192.168.8.102:8000/health`
3. You should see: `{"status":"healthy",...}`

## 🚀 After Fixing Firewall

1. **Restart Expo** (if it's running):
   ```bash
   # Stop Expo (Ctrl+C)
   npm start
   ```

2. **Try logging in again** on your mobile device

3. **The connection should work now!**

## ⚠️ Temporary Testing (Not Recommended)

If you just want to test quickly and don't want to modify firewall rules:

1. **Temporarily disable Windows Firewall:**
   - Open "Windows Security" → "Firewall & network protection"
   - Turn off firewall for your current network (not recommended for security)

2. **Remember to turn it back on after testing!**

## 📝 Notes

- The firewall rule will persist even after restarting your computer
- You can remove the rule later if needed using:
  ```powershell
  netsh advfirewall firewall delete rule name="Backend API Port 8000"
  ```
- Port 8000 is now open for incoming connections from your local network

