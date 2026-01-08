# Manual Windows Firewall Configuration Guide

## Quick Fix: Add Firewall Rule Manually

Since the automated script requires administrator approval, here's how to add the firewall rule manually:

### Method 1: Windows Defender Firewall GUI (Easiest)

1. **Open Windows Defender Firewall**
   - Press `Win + R`
   - Type: `wf.msc`
   - Press Enter

2. **Create New Inbound Rule**
   - Click "Inbound Rules" in the left panel
   - Click "New Rule..." in the right panel

3. **Configure Port Rule**
   - Select "Port" → Click "Next"
   - Select "TCP"
   - Enter "8000" in "Specific local ports"
   - Click "Next"

4. **Allow Connection**
   - Select "Allow the connection"
   - Click "Next"

5. **Apply to All Profiles**
   - Check: Domain, Private, Public
   - Click "Next"

6. **Name the Rule**
   - Name: `Python Backend Server - Port 8000`
   - Description: `Allow incoming connections to Python backend on port 8000`
   - Click "Finish"

### Method 2: Command Line (Requires Admin PowerShell)

Right-click PowerShell → "Run as Administrator", then run:

```powershell
New-NetFirewallRule -DisplayName "Python Backend Server - Port 8000" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow -Profile Any
```

### Method 3: Use Localhost (Temporary Workaround)

If you're testing on the same machine (web browser), update `.env`:

```env
EXPO_PUBLIC_API_URL=http://localhost:8000
```

Then restart Expo: `npx expo start`

## Verify the Fix

After adding the firewall rule, test with:

```powershell
# Test from command line
curl http://192.168.8.101:8000/health

# Or in PowerShell
Invoke-WebRequest -Uri "http://192.168.8.101:8000/health"
```

Expected response:
```json
{"status":"healthy","message":"Learning App Backend is running","version":"1.0.0"}
```

## Alternative: Use Tunnel Mode

You already have `npm run tunnel` running! Check the Expo terminal output for a tunnel URL (looks like `exp://...` or `https://...`). This bypasses firewall issues entirely.

Update `.env` to use the tunnel URL instead of the local IP.
