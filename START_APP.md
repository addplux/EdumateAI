# 🚀 How to Start Your App

## ✅ **Fixed! Easy Commands Now**

I've updated your `package.json` with simple commands that work on Windows!

---

## 📱 **For Android Phone (Recommended)**

```bash
npm run tunnel
```

**Then:**
1. Open **Expo Go** app on your phone (install from Play Store if needed)
2. Tap **"Scan QR Code"**
3. Point camera at QR code in terminal
4. App loads on your phone! 🎉

**Why tunnel?** Works even if computer and phone are on different networks!

---

## 🌐 **For Web Browser (Easiest)**

```bash
npm run web
```

Opens automatically in your browser!

---

## 📱 **Available Commands**

```bash
npm start         # Normal mode
npm run tunnel    # For Android phone (best!)
npm run web       # Open in browser
npm run android   # For Android emulator
npm run ios       # For iOS simulator (Mac only)
```

---

## 🎯 **Step-by-Step: First Time**

### 1. Install Expo Go on Phone
- Google Play Store
- Search "Expo Go"
- Install & open

### 2. Start Development Server
```bash
npm run tunnel
```

### 3. Scan QR Code
- In Expo Go app: Tap "Scan QR Code"
- Point camera at terminal QR code
- Wait 30-60 seconds for first load

### 4. Success! 🎉
Your app is now running on your phone!

---

## 🐛 **Troubleshooting**

### "Failed to install" error:
```bash
# Clear npm cache
npm cache clean --force

# Remove node_modules
rmdir /s node_modules  # Windows
# or: rm -rf node_modules  # Mac/Linux

# Reinstall
npm install
```

### "Can't connect to Metro":
```bash
# Clear Expo cache
npm run tunnel -- -c
```

### QR Code not appearing:
- Wait 30 seconds after running command
- Check terminal for errors
- Try: `npx expo start --tunnel`

---

## ✅ **Currently Running**

I just started the app with **tunnel mode** for you!

**Look for:**
- QR code in your terminal
- "Metro waiting on..." message
- URL starting with "exp://"

**Then:**
- Open Expo Go app on phone
- Scan the QR code
- Your app should load!

---

## 💡 **Quick Test on Web**

If phone is still having issues, test on web first:

```bash
npm run web
```

All features work:
- ✅ AI tutoring
- ✅ Programming Q&A  
- ✅ Video links
- ✅ Course content

Then fix phone connection later!

---

**Check your terminal for the QR code and scan it with Expo Go!** 📱✨

