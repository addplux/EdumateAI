# 📱 Expo Android Troubleshooting Guide

## 🔧 **Common Issues & Solutions**

### Issue 1: App Not Opening on Android Phone

#### ✅ **Solution A: Use Tunnel Mode**
```bash
npx expo start --tunnel
```
Then scan the QR code with Expo Go app.

**Why it works:** Tunnel bypasses network/firewall issues.

---

#### ✅ **Solution B: Same WiFi Network**

1. **Check both devices are on same WiFi:**
   - Computer: Check WiFi connection
   - Phone: Check WiFi connection
   - Must be SAME network!

2. **Restart Expo:**
   ```bash
   npx expo start
   ```

3. **Scan QR code** with Expo Go app

---

#### ✅ **Solution C: Manual Connection**

If QR code doesn't work:

1. **Note the connection URL** from terminal:
   ```
   Metro waiting on exp://192.168.x.x:8081
                      ↑ Copy this
   ```

2. **In Expo Go app:**
   - Tap "Enter URL manually"
   - Type the exp:// URL
   - Press "Connect"

---

#### ✅ **Solution D: Use Your Phone's IP**

1. **Get your phone's IP:**
   - Android: Settings → About → Status → IP address

2. **Start with LAN:**
   ```bash
   npx expo start --lan
   ```

3. **Scan QR code**

---

### Issue 2: "Unable to Connect to Metro"

**Solutions:**

1. **Clear Expo cache:**
   ```bash
   npx expo start -c
   ```

2. **Restart phone** and try again

3. **Reinstall Expo Go app** on phone

---

### Issue 3: Firewall Blocking Connection

**Windows Firewall:**

1. Press Windows key
2. Type "Firewall"
3. Click "Allow an app through firewall"
4. Find "Node.js" and check both Private and Public
5. Click OK
6. Restart Expo

---

### Issue 4: QR Code Not Scanning

**Try:**

1. **Use Expo Go's built-in scanner:**
   - Open Expo Go app
   - Tap "Scan QR Code"
   - Point camera at QR code

2. **Increase brightness:**
   - Make terminal window larger
   - Increase screen brightness

3. **Use manual URL entry:**
   - Copy the exp:// URL from terminal
   - Enter manually in Expo Go

---

## 🚀 **Recommended: Tunnel Mode**

**This works 99% of the time:**

```bash
# Stop current process (Ctrl+C)
npx expo start --tunnel
```

**Then:**
1. Install **Expo Go** from Play Store if not installed
2. Open Expo Go app
3. Scan QR code shown in terminal
4. App should load! 🎉

---

## 📱 **Step-by-Step: First Time Setup**

### 1. Install Expo Go on Android
- Open Google Play Store
- Search "Expo Go"
- Install the app
- Open it

### 2. Start Your Project
```bash
cd D:\project
npx expo start --tunnel
```

### 3. Connect
- In Expo Go app, tap "Scan QR Code"
- Point camera at QR code in terminal
- Wait for app to load (first time takes 1-2 minutes)

### 4. Success! 🎉
Your app should now be running on your phone!

---

## 🔍 **Check Connection**

### Verify Computer and Phone Can Connect:

**On Computer:**
```bash
ipconfig
# Note your IP address (e.g., 192.168.1.x)
```

**On Phone:**
- Settings → WiFi → Tap connected network
- Check IP is in same range (e.g., 192.168.1.y)

If different ranges → Different networks → Won't work!

**Solution:** Connect both to same WiFi

---

## ⚡ **Quick Fixes**

### Try These in Order:

1. **Restart Expo with tunnel:**
   ```bash
   npx expo start --tunnel
   ```

2. **Clear cache:**
   ```bash
   npx expo start -c --tunnel
   ```

3. **Check same WiFi:**
   - Both devices on same network

4. **Update Expo Go:**
   - Update app on phone

5. **Restart phone:**
   - Sometimes helps!

---

## 💡 **Alternative: Test on Web First**

If phone connection is tricky, test features on web:

```bash
npx expo start
# Press 'w' for web
```

All features work on web including:
- ✅ AI tutoring
- ✅ Programming Q&A
- ✅ Video links
- ✅ Progress tracking

Then fix phone connection later!

---

## 🐛 **Still Not Working?**

### Check These:

1. ✅ **Expo Go installed?** (from Play Store)
2. ✅ **Same WiFi?** (computer and phone)
3. ✅ **Firewall off?** (Windows firewall)
4. ✅ **Terminal shows QR?** (should see QR code)
5. ✅ **Using tunnel mode?** (`--tunnel` flag)

### Last Resort:

```bash
# Install ngrok for better tunneling
npm install -g @expo/ngrok

# Start with tunnel
npx expo start --tunnel
```

---

## 🎯 **Expected Behavior**

When working correctly:

```bash
$ npx expo start --tunnel

Starting Metro Bundler
› Metro waiting on exp://127.0.0.1:8081
› Scan the QR code above with Expo Go (Android)

▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄▄
█ ▄▄▄▄▄ █▀ █▀▀██ ▄▄▄▄▄ █     ← Scan this!
█ █   █ █▀ ▀ ▄▀█ █   █ █
...

› Press s │ switch to Expo Go
› Press a │ open Android
› Press w │ open web
```

**Scan QR code → App loads on phone!**

---

## ✅ **Current Command Running**

I've started Expo with **tunnel mode** for you. Look for:
- QR code in terminal
- Scan with Expo Go app
- Should connect now!

**Let me know if the QR code appears and if scanning works!** 📱✨

