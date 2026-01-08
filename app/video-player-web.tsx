import React, { useState, useRef, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, Dimensions, Platform, Alert } from 'react-native';
import { useRouter, useLocalSearchParams } from 'expo-router';
import { ArrowLeft, Play, Pause, Volume2, Maximize, RotateCcw, Clock, CheckCircle } from 'lucide-react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { analyticsTracker, LearningSession } from '../utils/analyticsTracker';
import { useAuth } from '../hooks/useAuth';

const { width: screenWidth, height: screenHeight } = Dimensions.get('window');

interface VideoData {
  id: string;
  title: string;
  url: string;
  duration: number;
  courseId: string;
  lessonId: string;
}

export default function VideoPlayerWeb() {
  const router = useRouter();
  const { user } = useAuth();
  const params = useLocalSearchParams();
  const videoRef = useRef<HTMLVideoElement>(null);
  
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentTime, setCurrentTime] = useState(0);
  const [duration, setDuration] = useState(0);
  const [volume, setVolume] = useState(0.8);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [showControls, setShowControls] = useState(true);
  const [isLoading, setIsLoading] = useState(true);
  const [progress, setProgress] = useState(0);
  const [videoData, setVideoData] = useState<VideoData | null>(null);
  const [sessionStartTime, setSessionStartTime] = useState<number>(0);
  const [lastProgressUpdate, setLastProgressUpdate] = useState<number>(0);

  // Set user ID for analytics
  useEffect(() => {
    if (user?.id) {
      analyticsTracker.setUserId(user.id);
    }
  }, [user?.id]);

  // Mock video data - replace with actual API call
  useEffect(() => {
    const mockVideoData: VideoData = {
      id: params.videoId as string || '1',
      title: params.title as string || 'JavaScript Fundamentals - Lesson 1',
      url: params.url as string || 'https://sample-videos.com/zip/10/mp4/SampleVideo_1280x720_1mb.mp4',
      duration: 300, // 5 minutes
      courseId: params.courseId as string || '1',
      lessonId: params.lessonId as string || '1'
    };
    setVideoData(mockVideoData);
  }, [params]);

  const startSessionTracking = async () => {
    if (!videoData) return;
    
    try {
      setSessionStartTime(Date.now());
      await analyticsTracker.trackLessonStart(videoData.courseId, videoData.lessonId);
      console.log('Session tracking started');
    } catch (error) {
      console.error('Error starting session tracking:', error);
    }
  };

  const updateSessionProgress = async (progressPercentage: number) => {
    if (!videoData) return;
    
    // Only update every 30 seconds to avoid spam
    if (Date.now() - lastProgressUpdate < 30000) return;
    
    try {
      const sessionDuration = (Date.now() - sessionStartTime) / (1000 * 60); // minutes
      await analyticsTracker.trackLessonProgress(
        videoData.courseId,
        videoData.lessonId,
        sessionDuration,
        progressPercentage
      );
      setLastProgressUpdate(Date.now());
      console.log('Session progress updated:', progressPercentage);
    } catch (error) {
      console.error('Error updating session progress:', error);
    }
  };

  const completeSession = async () => {
    if (!videoData) return;
    
    try {
      const sessionDuration = (Date.now() - sessionStartTime) / (1000 * 60); // minutes
      await analyticsTracker.trackVideoCompletion(
        videoData.courseId,
        videoData.lessonId,
        sessionDuration,
        100
      );
      console.log('Session completed successfully');
    } catch (error) {
      console.error('Error completing session:', error);
    }
  };

  const handlePlayPause = () => {
    if (!videoRef.current) return;
    
    if (isPlaying) {
      videoRef.current.pause();
    } else {
      videoRef.current.play();
    }
    setIsPlaying(!isPlaying);
  };

  const handleSeek = (time: number) => {
    if (!videoRef.current) return;
    videoRef.current.currentTime = time;
  };

  const handleVolumeChange = (newVolume: number) => {
    if (!videoRef.current) return;
    videoRef.current.volume = newVolume;
    setVolume(newVolume);
  };

  const handleFullscreen = () => {
    if (!videoRef.current) return;
    
    if (document.fullscreenElement) {
      document.exitFullscreen();
    } else {
      videoRef.current.requestFullscreen();
    }
    setIsFullscreen(!isFullscreen);
  };

  const handleTimeUpdate = () => {
    if (!videoRef.current) return;
    
    const current = videoRef.current.currentTime;
    const total = videoRef.current.duration;
    
    setCurrentTime(current);
    setDuration(total);
    
    const progressPercentage = (current / total) * 100;
    setProgress(progressPercentage);
    
    // Update analytics every 10% progress
    if (Math.floor(progressPercentage) % 10 === 0 && Math.floor(progressPercentage) > 0) {
      updateSessionProgress(progressPercentage);
    }
  };

  const handleVideoEnd = async () => {
    setIsPlaying(false);
    await completeSession();
    Alert.alert('Congratulations!', 'You have completed this lesson!');
  };

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  const handleControlsTimeout = () => {
    setTimeout(() => {
      if (isPlaying) {
        setShowControls(false);
      }
    }, 3000);
  };

  useEffect(() => {
    if (isPlaying) {
      handleControlsTimeout();
    } else {
      setShowControls(true);
    }
  }, [isPlaying]);

  useEffect(() => {
    if (videoData) {
      startSessionTracking();
    }
  }, [videoData]);

  if (!videoData) {
    return (
      <View style={styles.container}>
        <Text style={styles.loadingText}>Loading video...</Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      {/* Web Video Player */}
      <View style={styles.videoContainer}>
        <video
          ref={videoRef}
          style={styles.video}
          src={videoData.url}
          onLoadedData={() => setIsLoading(false)}
          onTimeUpdate={handleTimeUpdate}
          onEnded={handleVideoEnd}
          onPlay={() => setIsPlaying(true)}
          onPause={() => setIsPlaying(false)}
          onVolumeChange={(e) => setVolume(e.currentTarget.volume)}
          preload="metadata"
          playsInline
          controls={false} // We'll use custom controls
        />
        
        {/* Loading Spinner */}
        {isLoading && (
          <View style={styles.loadingContainer}>
            <Text style={styles.loadingText}>Loading video...</Text>
          </View>
        )}
        
        {/* Video Controls Overlay */}
        {showControls && (
          <LinearGradient
            colors={['transparent', 'rgba(0,0,0,0.7)']}
            style={styles.controlsOverlay}
          >
            {/* Top Bar */}
            <View style={styles.topBar}>
              <TouchableOpacity
                style={styles.backButton}
                onPress={() => router.back()}
              >
                <ArrowLeft size={24} color="#fff" />
              </TouchableOpacity>
              <Text style={styles.videoTitle} numberOfLines={1}>
                {videoData.title}
              </Text>
              <View style={styles.placeholder} />
            </View>
            
            {/* Bottom Controls */}
            <View style={styles.bottomControls}>
              {/* Progress Bar */}
              <View style={styles.progressContainer}>
                <View style={styles.progressBar}>
                  <View 
                    style={[styles.progressFill, { width: `${progress}%` }]}
                  />
                  <TouchableOpacity
                    style={[styles.progressThumb, { left: `${progress}%` }]}
                    onPress={() => {
                      // Handle seeking
                    }}
                  />
                </View>
              </View>
              
              {/* Control Buttons */}
              <View style={styles.controlButtons}>
                <TouchableOpacity
                  style={styles.controlButton}
                  onPress={handlePlayPause}
                >
                  {isPlaying ? (
                    <Pause size={24} color="#fff" />
                  ) : (
                    <Play size={24} color="#fff" />
                  )}
                </TouchableOpacity>
                
                <View style={styles.timeContainer}>
                  <Text style={styles.timeText}>
                    {formatTime(currentTime)} / {formatTime(duration)}
                  </Text>
                </View>
                
                <View style={styles.volumeContainer}>
                  <Volume2 size={20} color="#fff" />
                  <View style={styles.volumeSlider}>
                    <View 
                      style={[styles.volumeFill, { width: `${volume * 100}%` }]}
                    />
                    <TouchableOpacity
                      style={[styles.volumeThumb, { left: `${volume * 100}%` }]}
                      onPress={() => {
                        // Handle volume change
                      }}
                    />
                  </View>
                </View>
                
                <TouchableOpacity
                  style={styles.controlButton}
                  onPress={handleFullscreen}
                >
                  <Maximize size={20} color="#fff" />
                </TouchableOpacity>
              </View>
            </View>
          </LinearGradient>
        )}
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000',
  },
  videoContainer: {
    flex: 1,
    position: 'relative',
  },
  video: {
    width: '100%',
    height: '100%',
    backgroundColor: '#000',
  },
  loadingContainer: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: 'rgba(0,0,0,0.8)',
  },
  loadingText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '500',
  },
  controlsOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    justifyContent: 'space-between',
    padding: 20,
  },
  topBar: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingTop: 20,
  },
  backButton: {
    padding: 8,
    borderRadius: 20,
    backgroundColor: 'rgba(0,0,0,0.5)',
  },
  videoTitle: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    flex: 1,
    marginHorizontal: 16,
  },
  placeholder: {
    width: 40,
  },
  bottomControls: {
    paddingBottom: 20,
  },
  progressContainer: {
    marginBottom: 16,
  },
  progressBar: {
    height: 4,
    backgroundColor: 'rgba(255,255,255,0.3)',
    borderRadius: 2,
    position: 'relative',
  },
  progressFill: {
    height: '100%',
    backgroundColor: '#007bff',
    borderRadius: 2,
  },
  progressThumb: {
    position: 'absolute',
    top: -6,
    width: 16,
    height: 16,
    backgroundColor: '#007bff',
    borderRadius: 8,
    transform: [{ translateX: -8 }],
  },
  controlButtons: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  controlButton: {
    padding: 12,
    borderRadius: 25,
    backgroundColor: 'rgba(0,0,0,0.5)',
  },
  timeContainer: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  timeText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '500',
    marginHorizontal: 16,
  },
  volumeContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
    marginHorizontal: 16,
  },
  volumeSlider: {
    height: 4,
    backgroundColor: 'rgba(255,255,255,0.3)',
    borderRadius: 2,
    flex: 1,
    marginLeft: 8,
    position: 'relative',
  },
  volumeFill: {
    height: '100%',
    backgroundColor: '#007bff',
    borderRadius: 2,
  },
  volumeThumb: {
    position: 'absolute',
    top: -6,
    width: 16,
    height: 16,
    backgroundColor: '#007bff',
    borderRadius: 8,
    transform: [{ translateX: -8 }],
  },
});
