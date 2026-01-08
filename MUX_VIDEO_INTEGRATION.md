# Mux Video Integration Guide

## ✅ **Mux Video Support Added!**

Your video player now supports **Mux Video** for high-quality, adaptive streaming on the web platform.

## 🎯 **What's Included**

### 1. **HLS Streaming Support**
- ✅ Automatic HLS.js loading for non-Safari browsers
- ✅ Native HLS support for Safari
- ✅ Adaptive bitrate streaming
- ✅ Cross-browser compatibility

### 2. **Mux Video Utilities** (`utils/muxVideo.ts`)
- `getMuxPlaybackUrl()` - Convert playback ID to HLS URL
- `getMuxThumbnailUrl()` - Get thumbnail images
- `isMuxVideo()` - Detect Mux videos
- `extractMuxPlaybackId()` - Extract ID from URLs
- `getMuxHlsUrl()` - Smart URL conversion

## 📖 **How to Use**

### **Option 1: Direct HLS URL (Recommended)**

```typescript
// In your component
<VideoPlayer
  videoUrl="https://stream.mux.com/YOUR_PLAYBACK_ID.m3u8"
  videoId="video-1"
  courseId="course-1"
  title="My Mux Video"
/>
```

### **Option 2: Mux Playback ID**

```typescript
import { getMuxHlsUrl } from '../utils/muxVideo';

// Use Mux playback ID directly
const playbackId = "YOUR_PLAYBACK_ID";
const hlsUrl = getMuxHlsUrl(playbackId);

<VideoPlayer
  videoUrl={hlsUrl}
  videoId="video-1"
  courseId="course-1"
  title="My Mux Video"
/>
```

### **Option 3: Automatic Detection**

```typescript
// The player automatically detects Mux videos and converts them
<VideoPlayer
  videoUrl="YOUR_PLAYBACK_ID"  // Just the ID works!
  videoId="video-1"
  courseId="course-1"
  title="My Mux Video"
/>
```

## 🔧 **How It Works**

1. **Detection**: Player detects if URL is a Mux video (contains `mux.com` or `.m3u8`)
2. **URL Conversion**: Converts playback IDs to HLS URLs automatically
3. **HLS Loading**: 
   - Safari: Uses native HLS support
   - Other browsers: Dynamically loads HLS.js library
4. **Playback**: Uses HTML5 video with HLS streaming

## 📝 **Example: Using Mux API**

### **Get Video from Mux API** (Backend - Python)

**Important**: Never use Mux API directly from frontend! Always call from your backend to protect credentials.

```python
import requests
import base64
from fastapi import APIRouter, HTTPException

router = APIRouter()

# Store these as environment variables in your backend
MUX_TOKEN_ID = os.getenv("MUX_TOKEN_ID")
MUX_TOKEN_SECRET = os.getenv("MUX_TOKEN_SECRET")

@router.get("/api/mux/video/{asset_id}")
async def get_mux_video(asset_id: str):
    """Get Mux video playback URL from asset ID"""
    
    # Authenticate with Mux API using Basic Auth
    credentials = f"{MUX_TOKEN_ID}:{MUX_TOKEN_SECRET}"
    encoded_credentials = base64.b64encode(credentials.encode()).decode()
    
    headers = {
        "Authorization": f"Basic {encoded_credentials}",
        "Content-Type": "application/json"
    }
    
    # Get asset details from Mux
    response = requests.get(
        f"https://api.mux.com/video/v1/assets/{asset_id}",
        headers=headers
    )
    
    if response.status_code != 200:
        raise HTTPException(
            status_code=response.status_code, 
            detail=f"Mux API error: {response.text}"
        )
    
    data = response.json()
    asset = data['data']
    
    # Check if video is ready
    if asset['status'] != 'ready':
        raise HTTPException(
            status_code=202, 
            detail=f"Video still processing. Status: {asset['status']}"
        )
    
    # Get playback ID
    if not asset.get('playback_ids') or len(asset['playback_ids']) == 0:
        raise HTTPException(status_code=404, detail="No playback ID found")
    
    playback_id = asset['playback_ids'][0]['id']
    hls_url = f"https://stream.mux.com/{playback_id}.m3u8"
    thumbnail_url = f"https://image.mux.com/{playback_id}/thumbnail.png"
    
    return {
        "hlsUrl": hls_url,
        "playbackId": playback_id,
        "thumbnailUrl": thumbnail_url,
        "duration": asset.get('duration'),
        "status": asset['status']
    }
```

### **Node.js/TypeScript Backend Example**

```typescript
import axios from 'axios';
import { Router } from 'express';

const router = Router();

const MUX_TOKEN_ID = process.env.MUX_TOKEN_ID!;
const MUX_TOKEN_SECRET = process.env.MUX_TOKEN_SECRET!;

router.get('/api/mux/video/:assetId', async (req, res) => {
  const { assetId } = req.params;
  
  try {
    const response = await axios.get(
      `https://api.mux.com/video/v1/assets/${assetId}`,
      {
        auth: {
          username: MUX_TOKEN_ID,
          password: MUX_TOKEN_SECRET,
        },
      }
    );
    
    const asset = response.data.data;
    
    if (asset.status !== 'ready') {
      return res.status(202).json({ 
        status: asset.status,
        message: 'Video still processing' 
      });
    }
    
    const playbackId = asset.playback_ids[0].id;
    
    res.json({
      hlsUrl: `https://stream.mux.com/${playbackId}.m3u8`,
      playbackId,
      thumbnailUrl: `https://image.mux.com/${playbackId}/thumbnail.png`,
      duration: asset.duration,
      status: asset.status,
    });
  } catch (error: any) {
    res.status(500).json({ 
      error: 'Failed to fetch Mux video',
      details: error.message 
    });
  }
});
```

### **Use in React Component**

```typescript
// app/(tabs)/video-player.tsx or wherever you use VideoPlayer
import { useState, useEffect } from 'react';
import VideoPlayer from '../../components/VideoPlayer';

const [videoData, setVideoData] = useState<any>(null);
const [loading, setLoading] = useState(true);

useEffect(() => {
  const fetchMuxVideo = async () => {
    try {
      // Fetch video details from your backend
      // Your backend should call Mux API and return the playback URL
      const response = await fetch('/api/mux/video/YOUR_ASSET_ID');
      
      if (!response.ok) {
        throw new Error('Failed to fetch video');
      }
      
      const data = await response.json();
      
      setVideoData({
        videoUrl: data.hlsUrl,  // HLS stream URL
        playbackId: data.playbackId,
        thumbnailUrl: data.thumbnailUrl,  // Auto-generated Mux thumbnail
        videoId: 'video-1',
        title: 'My Mux Video'
      });
    } catch (error) {
      console.error('Error fetching Mux video:', error);
    } finally {
      setLoading(false);
    }
  };
  
  fetchMuxVideo();
}, []);

// Then use it
{loading ? (
  <Text>Loading video...</Text>
) : videoData ? (
  <VideoPlayer
    videoUrl={videoData.videoUrl}
    videoId={videoData.videoId}
    courseId={courseId}
    title={videoData.title}
    thumbnailUrl={videoData.thumbnailUrl}
    autoPlay={false}
  />
) : (
  <Text>Video not available</Text>
)}
```

### **Direct Playback ID Usage** (Simplest)

```typescript
// If you already have a Mux playback ID, just pass it directly:
import { getMuxHlsUrl } from '../../utils/muxVideo';

const playbackId = "YOUR_PLAYBACK_ID";

<VideoPlayer
  videoUrl={getMuxHlsUrl(playbackId)}  // Converts to HLS URL
  // OR just pass the ID - player auto-detects Mux:
  videoUrl={playbackId}  // Works too!
  videoId="video-1"
  courseId="course-1"
  title="My Mux Video"
/>
```

## 🎨 **Features**

- ✅ **Adaptive Streaming**: Automatically adjusts quality
- ✅ **Cross-Browser**: Works on Chrome, Firefox, Safari, Edge
- ✅ **Error Recovery**: Automatic retry on network errors
- ✅ **All Controls**: Play, pause, seek, volume, speed controls
- ✅ **Progress Tracking**: Full integration with your tracking system
- ✅ **Udemy-Style UI**: Beautiful, distraction-free player

## 🔐 **Important Notes**

1. **CORS**: Ensure your Mux videos have CORS enabled for your domain
2. **Playback Policy**: Use `public` playback policy for easy access (or `signed` for security)
3. **Authentication**: 
   - **Never** expose Mux API credentials in frontend code
   - Always call Mux API from your backend
   - Use environment variables for credentials
4. **Thumbnails**: Auto-generated from Mux playback ID, or use `getMuxThumbnailUrl()` for custom thumbnails
5. **Video Upload**: Use Mux API or dashboard to upload videos first, then get the asset ID/playback ID

## 📚 **Mux API Documentation**

- [Mux Video API Docs](https://docs.mux.com/api-reference/video)
- [Mux Playback Guide](https://docs.mux.com/guides/video/play-your-videos)
- [Mux HLS Guide](https://docs.mux.com/guides/video/use-hls-js)

## 🚀 **Next Steps**

1. **Upload Videos to Mux** (using their API or dashboard)
2. **Get Playback IDs** from your Mux assets
3. **Use in VideoPlayer** - it will automatically handle HLS streaming!

The player now supports:
- ✅ Regular MP4 videos
- ✅ Mux HLS streams
- ✅ YouTube embeds (separate component)
- ✅ Any direct video URL

