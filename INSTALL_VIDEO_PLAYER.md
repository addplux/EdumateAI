# 📦 Quick Install - Video Player

## ✅ No Installation Required!

The video player uses **native Linking API** - no extra packages needed!

Works on:
- ✅ iOS - Opens in YouTube app or Safari
- ✅ Android - Opens in YouTube app or Chrome  
- ✅ Web - Opens in new browser tab
- ✅ All Expo platforms

## ✅ Test It

1. Start your app:
   ```bash
   npm start
   ```

2. In the app - try either course:
   
   **Option 1: JavaScript Fundamentals**
   - Go to **"Learn"** tab
   - Find **"🌐 JavaScript Fundamentals"** course  
   - Tap **"Start Course"**
   - Tap **"Watch on YouTube"**
   - [JavaScript video](https://www.youtube.com/watch?v=EerdGm-ehJQ) opens! 🎥
   
   **Option 2: Data Structures**
   - Go to **"Learn"** tab
   - Find **"🧠 Data Structures"** course  
   - Tap **"Start Course"**
   - Tap **"Watch on YouTube"**
   - [Data Structures video](https://www.youtube.com/watch?v=CBYHwZcbD-s) opens! 🎥

## 🎯 What Happens

When you click "Start Course" on Data Structures:
→ Opens video player
→ Plays: https://www.youtube.com/watch?v=CBYHwZcbD-s
→ Shows course info and learning objectives

## 📚 Add More Videos

Edit `app/(tabs)/learn.tsx` in the `handleStartCourse` function:

```typescript
if (course.id === '1') {  // Add your course
  router.push({
    pathname: '/(tabs)/video-player',
    params: {
      videoId: 'YOUR_VIDEO_ID',
      courseTitle: 'Your Course Name',
      lessonTitle: 'Lesson Title'
    }
  });
}
```

Done! 🎉

