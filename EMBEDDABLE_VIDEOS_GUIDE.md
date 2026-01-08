# Guide: How to Find Embeddable YouTube Videos

## ✅ **Videos That Work (Embedding Allowed):**

These popular programming channels allow embedding:

### **JavaScript:**
- freeCodeCamp.org - "JavaScript Programming - Full Course"
  - Video ID: `PkZNo7MFNFg`
  - Duration: 3h 26m
  - ✅ Embedding: Allowed

- Traversy Media - "JavaScript Crash Course For Beginners"
  - Video ID: `hdI2bqOjy3c`
  - Duration: 1h 40m
  - ✅ Embedding: Allowed

### **React:**
- freeCodeCamp.org - "React Course - Beginner's Tutorial"
  - Video ID: `bMknfKXIFA8`
  - Duration: 12h
  - ✅ Embedding: Allowed

- Codevolution - "ReactJS Tutorial for Beginners"
  - Video ID: `QFaFIcGhPoM` (playlist)
  - ✅ Embedding: Allowed

### **Python:**
- freeCodeCamp.org - "Python for Beginners - Full Course"
  - Video ID: `rfscVS0vtbw`
  - Duration: 4h 26m
  - ✅ Embedding: Allowed

- Programming with Mosh - "Python Tutorial for Beginners"
  - Video ID: `_uQrJ0TkZlc`
  - Duration: 6h 14m
  - ✅ Embedding: Allowed

---

## 🔍 **How to Check if a Video is Embeddable:**

### Method 1: Quick Test
1. Go to YouTube video
2. Click "Share" button
3. Click "Embed"
4. If you see embed code → ✅ Embeddable
5. If you see "Video unavailable" → ❌ Not embeddable

### Method 2: Use YouTube Data API
```python
# Check if video allows embedding
import requests

def check_embeddable(video_id):
    api_key = "YOUR_YOUTUBE_API_KEY"
    url = f"https://www.googleapis.com/youtube/v3/videos?id={video_id}&part=status&key={api_key}"
    response = requests.get(url)
    data = response.json()
    
    if data['items']:
        embeddable = data['items'][0]['status']['embeddable']
        return embeddable
    return False
```

---

## 🛠️ **How to Update Videos in Your App:**

### Find the video configuration file:
Look for files that define course videos (usually in `/backend/app/data/` or similar)

### Update video IDs:
Replace restricted video IDs with embeddable ones from the list above.

Example:
```json
{
  "course_id": "javascript-fundamentals",
  "lessons": [
    {
      "id": "1",
      "title": "JavaScript Basics",
      "video_id": "PkZNo7MFNFg",  // ✅ Use embeddable video
      "duration": 12360
    }
  ]
}
```

---

## 💡 **Alternative: Use Direct Video Files**

Instead of YouTube, you can use:

1. **Mux** (Video hosting service)
   - Upload your own videos
   - Full embedding control
   - Better tracking

2. **Vimeo** (More embedding-friendly)
   - Most videos allow embedding
   - Better player controls

3. **Self-hosted videos**
   - Upload MP4 files to your server
   - Complete control
   - No restrictions

---

## 🎬 **Recommended Channels (Embedding-Friendly):**

- ✅ freeCodeCamp.org
- ✅ Traversy Media
- ✅ The Net Ninja
- ✅ Academind
- ✅ Codevolution
- ✅ Web Dev Simplified

---

## 🚫 **Channels Often Restricted:**

- ❌ Some Udemy course clips
- ❌ Some paid course previews
- ❌ Music videos
- ❌ Movie trailers
- ❌ Some corporate training videos
