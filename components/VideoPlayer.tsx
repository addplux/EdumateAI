/**
 * Cross-platform Video Player Component
 * Uses expo-av as primary, expo-video as fallback for native (iOS/Android)
 * Uses HTML5 video player for web
 * Integrated with video progress tracking
 */

import React, { useState, useRef, useEffect } from 'react';
import { 
  View, 
  Text, 
  StyleSheet, 
  TouchableOpacity, 
  Dimensions, 
  Platform, 
  ActivityIndicator,
  Modal,
  StatusBar
} from 'react-native';
import { Video as ExpoAVVideo, ResizeMode, AVPlaybackStatus } from 'expo-av';
import { VideoView, useVideoPlayer } from 'expo-video';
import { 
  Play, 
  Pause, 
  Volume2, 
  VolumeX, 
  Maximize, 
  Minimize,
  SkipBack,
  SkipForward,
  X
} from 'lucide-react-native';
import { LinearGradient } from 'expo-linear-gradient';
import { useTheme } from '../hooks/useTheme';
import { videoProgressTracker } from '../utils/videoProgress';
import { useAuth } from '../hooks/useAuth';
import { getMuxHlsUrl, isMuxVideo } from '../utils/muxVideo';
import WebVideoPlayerNative from './WebVideoPlayerNative';

const { width: SCREEN_WIDTH, height: SCREEN_HEIGHT } = Dimensions.get('window');

interface VideoPlayerProps {
  videoUrl: string;
  videoId: string;
  courseId: string;
  title?: string;
  thumbnailUrl?: string;
  onClose?: () => void;
  autoPlay?: boolean;
  showControls?: boolean;
  startTime?: number; // Resume from this time in seconds
}

type PlayerType = 'expo-av' | 'expo-video' | 'webview';

export default function VideoPlayer({
  videoUrl,
  videoId,
  courseId,
  title = 'Video Player',
  thumbnailUrl,
  onClose,
  autoPlay = false,
  showControls = true,
  startTime = 0
}: VideoPlayerProps) {
  const { colors } = useTheme();
  const { user } = useAuth();
  const expoAVVideoRef = useRef<ExpoAVVideo>(null);
  
  // Player selection state - try expo-av first, fallback to expo-video
  const [playerType, setPlayerType] = useState<PlayerType>('expo-av');
  const [playerError, setPlayerError] = useState<string | null>(null);
  
  const [isPlaying, setIsPlaying] = useState(autoPlay);
  const [isLoading, setIsLoading] = useState(true);
  const [currentTime, setCurrentTime] = useState(startTime);
  const [duration, setDuration] = useState(0);
  const [volume, setVolume] = useState(1.0);
  const [isMuted, setIsMuted] = useState(false);
  
  // Expo-video player hook (initialized after state declarations)
  const expoVideoPlayer = useVideoPlayer(videoUrl, (player) => {
    player.loop = false;
    player.muted = isMuted;
    player.volume = volume;
    if (startTime > 0) {
      player.currentTime = startTime;
    }
  });

  // Sync volume and mute state with expo-video player
  useEffect(() => {
    if (playerType === 'expo-video' && expoVideoPlayer) {
      expoVideoPlayer.volume = volume;
      expoVideoPlayer.muted = isMuted;
    }
  }, [volume, isMuted, playerType, expoVideoPlayer]);

  // Auto-play expo-video if requested
  useEffect(() => {
    if (playerType === 'expo-video' && expoVideoPlayer && autoPlay) {
      expoVideoPlayer.play();
    }
  }, [playerType, expoVideoPlayer, autoPlay]);
  const [showPlayerControls, setShowPlayerControls] = useState(showControls);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  
  const userId = user?.id || 'anonymous';
  const lastProgressUpdate = useRef<number>(0);
  const controlsTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // Start tracking when video loads
  useEffect(() => {
    const initializeVideo = async () => {
      try {
        // Start tracking
        await videoProgressTracker.startTracking(
          videoId,
          courseId,
          userId,
          duration || 0
        );
      } catch (error) {
        console.error('Error initializing video tracking:', error);
      }
    };

    if (videoId && courseId) {
      initializeVideo();
    }
  }, [videoId, courseId, userId]);

  // Seek to startTime when duration is loaded (for resume functionality)
  useEffect(() => {
    if (startTime > 0 && duration > 0 && Platform.OS !== 'web') {
      const seekToStartTime = async () => {
        try {
          // Wait a bit for video to be ready
          await new Promise(resolve => setTimeout(resolve, 500));
          
          if (playerType === 'expo-av' && expoAVVideoRef.current) {
            await expoAVVideoRef.current.setPositionAsync(startTime * 1000);
            setCurrentTime(startTime);
            console.log(`▶️ Resumed video to ${startTime.toFixed(1)}s`);
          } else if (playerType === 'expo-video' && expoVideoPlayer) {
            expoVideoPlayer.currentTime = startTime;
            setCurrentTime(startTime);
            console.log(`▶️ Resumed video to ${startTime.toFixed(1)}s`);
          }
        } catch (error) {
          console.error('Error seeking to start time:', error);
        }
      };
      
      seekToStartTime();
    }
  }, [startTime, duration, playerType, Platform.OS]);

  // Update progress tracking
  const updateProgressTracking = async (current: number, total: number) => {
    // Only update every 5 seconds to avoid spam
    const now = Date.now();
    if (now - lastProgressUpdate.current < 5000) return;
    
    try {
      await videoProgressTracker.updateProgress(
        current,
        total,
        videoId,
        courseId,
        userId
      );
      lastProgressUpdate.current = now;
      
      // Check if video is completed (90% or more)
      const completionPercentage = (current / total) * 100;
      if (completionPercentage >= 90 && !error) {
        await videoProgressTracker.markVideoCompleted(videoId, courseId, userId);
      }
    } catch (error) {
      console.error('Error updating progress:', error);
    }
  };

  // Handle video status update (expo-av)
  const handlePlaybackStatusUpdate = (status: AVPlaybackStatus) => {
    if (!status.isLoaded) {
      if (status.error) {
        console.error('expo-av error, falling back to expo-video:', status.error);
        // Fallback to expo-video if expo-av fails
        if (playerType === 'expo-av' && Platform.OS !== 'web') {
          setPlayerType('expo-video');
          setPlayerError(null);
          setIsLoading(true);
          return;
        }
        setError(`Error loading video: ${status.error}`);
        setIsLoading(false);
      }
      return;
    }

    setIsPlaying(status.isPlaying);
    setIsLoading(status.isBuffering);
    
    if (status.durationMillis) {
      setDuration(status.durationMillis / 1000);
    }
    
    if (status.positionMillis !== undefined) {
      const current = status.positionMillis / 1000;
      setCurrentTime(current);
      
      if (status.durationMillis) {
        const total = status.durationMillis / 1000;
        const progressPercent = (current / total) * 100;
        setProgress(progressPercent);
        updateProgressTracking(current, total);
      }
    }

    if (status.didJustFinish) {
      setIsPlaying(false);
      // Mark as completed
      videoProgressTracker.markVideoCompleted(videoId, courseId, userId);
    }
  };

  // Handle expo-video status updates (polling approach)
  useEffect(() => {
    if (playerType !== 'expo-video' || !expoVideoPlayer) return;

    const interval = setInterval(() => {
      if (!expoVideoPlayer) return;

      try {
        const playing = expoVideoPlayer.playing;
        const currentTime = expoVideoPlayer.currentTime || 0;
        const durationValue = expoVideoPlayer.duration || 0;

        setIsPlaying(playing);
        
        if (durationValue > 0) {
          setDuration(durationValue);
          setCurrentTime(currentTime);
          
          const progressPercent = (currentTime / durationValue) * 100;
          setProgress(progressPercent);
          updateProgressTracking(currentTime, durationValue);

          // Check if video completed
          if (currentTime >= durationValue * 0.9 && durationValue > 0) {
            setIsPlaying(false);
            videoProgressTracker.markVideoCompleted(videoId, courseId, userId);
          }
        }
      } catch (error) {
        console.error('Error reading expo-video status:', error);
      }
    }, 250); // Update every 250ms

    // Initial load check
    if (expoVideoPlayer.duration) {
      setDuration(expoVideoPlayer.duration);
      setIsLoading(false);
    }

    return () => {
      clearInterval(interval);
    };
  }, [playerType, expoVideoPlayer, videoId, courseId, userId, updateProgressTracking]);

  // Web platform: Use native HTML5 video player (no WebView)
  const renderWebPlayer = () => {
    // Convert Mux playback ID to HLS URL if needed
    let finalVideoUrl = videoUrl;
    if (isMuxVideo(videoUrl)) {
      finalVideoUrl = getMuxHlsUrl(videoUrl);
      console.log('📹 Mux video detected, using HLS URL:', finalVideoUrl);
    }

    // Use native HTML5 video player for web (WebView not supported on web)
    // Supports both regular MP4 and Mux HLS streams
    return (
      <WebVideoPlayerNative
        videoUrl={finalVideoUrl}
        videoId={videoId}
        courseId={courseId}
        title={title}
        thumbnailUrl={thumbnailUrl}
        onClose={onClose}
        autoPlay={autoPlay}
        showControls={showControls}
        startTime={startTime}
        onComplete={() => {
          videoProgressTracker.markVideoCompleted(videoId, courseId, userId);
        }}
      />
    );
  };

  // Native platform: expo-av player
  const renderExpoAVPlayer = () => {
    return (
      <View style={styles.nativeContainer}>
        <ExpoAVVideo
          ref={expoAVVideoRef}
          source={{ uri: videoUrl }}
          style={styles.video}
          useNativeControls={false}
          resizeMode={ResizeMode.CONTAIN}
          isLooping={false}
          shouldPlay={isPlaying}
          volume={isMuted ? 0 : volume}
          positionMillis={startTime * 1000}
          onPlaybackStatusUpdate={handlePlaybackStatusUpdate}
          onLoadStart={() => setIsLoading(true)}
          onLoad={() => setIsLoading(false)}
          onError={(error) => {
            console.error('expo-av error, falling back to expo-video:', error);
            if (playerType === 'expo-av' && Platform.OS !== 'web') {
              setPlayerType('expo-video');
              setPlayerError(null);
            } else {
              setError('Failed to load video. Please check your connection and try again.');
              setIsLoading(false);
            }
          }}
        />
        
        {isLoading && (
          <View style={styles.loadingOverlay}>
            <View style={styles.loadingSpinner}>
              <ActivityIndicator size="large" color="#5624d0" />
            </View>
          </View>
        )}
        
        {error && (
          <View style={styles.errorOverlay}>
            <Text style={styles.errorText}>{error}</Text>
            <TouchableOpacity 
              style={styles.retryButton}
              onPress={async () => {
                setError(null);
                setIsLoading(true);
                try {
                  if (expoAVVideoRef.current) {
                    await expoAVVideoRef.current.unloadAsync();
                    await expoAVVideoRef.current.loadAsync({ uri: videoUrl }, { shouldPlay: false });
                  }
                } catch (err) {
                  // Try expo-video fallback
                  if (Platform.OS !== 'web') {
                    setPlayerType('expo-video');
                  } else {
                    setError('Failed to reload video');
                    setIsLoading(false);
                  }
                }
              }}
            >
              <Text style={styles.retryButtonText}>Retry</Text>
            </TouchableOpacity>
          </View>
        )}
      </View>
    );
  };

  // Native platform: expo-video player (fallback)
  const renderExpoVideoPlayer = () => {
    if (!expoVideoPlayer) {
      return (
        <View style={styles.nativeContainer}>
          <View style={styles.loadingOverlay}>
            <Text style={styles.errorText}>Initializing video player...</Text>
          </View>
        </View>
      );
    }

    return (
      <View style={styles.nativeContainer}>
        <VideoView
          player={expoVideoPlayer}
          style={styles.video}
          contentFit="contain"
          nativeControls={false}
          allowsFullscreen={false}
        />
        
        {isLoading && (
          <View style={styles.loadingOverlay}>
            <View style={styles.loadingSpinner}>
              <ActivityIndicator size="large" color="#5624d0" />
            </View>
          </View>
        )}
        
        {error && (
          <View style={styles.errorOverlay}>
            <Text style={styles.errorText}>{error}</Text>
            <TouchableOpacity 
              style={styles.retryButton}
              onPress={() => {
                setError(null);
                setIsLoading(true);
                // Reinitialize expo-video player
                expoVideoPlayer.replace(videoUrl);
              }}
            >
              <Text style={styles.retryButtonText}>Retry</Text>
            </TouchableOpacity>
          </View>
        )}
      </View>
    );
  };

  // Native platform: render appropriate player
  const renderNativePlayer = () => {
    if (playerType === 'expo-video') {
      return renderExpoVideoPlayer();
    }
    return renderExpoAVPlayer();
  };

  // Control handlers
  const handlePlayPause = async () => {
    if (Platform.OS !== 'web') {
      try {
        if (playerType === 'expo-av' && expoAVVideoRef.current) {
          if (isPlaying) {
            await expoAVVideoRef.current.pauseAsync();
          } else {
            await expoAVVideoRef.current.playAsync();
          }
        } else if (playerType === 'expo-video' && expoVideoPlayer) {
          if (isPlaying) {
            expoVideoPlayer.pause();
          } else {
            expoVideoPlayer.play();
          }
        }
      } catch (error) {
        console.error('Error toggling play/pause:', error);
        // Fallback to expo-video if expo-av fails
        if (playerType === 'expo-av') {
          console.log('Falling back to expo-video due to play/pause error');
          setPlayerType('expo-video');
        }
      }
    }
    setIsPlaying(!isPlaying);
    showControlsTemporarily();
  };

  const handleSeek = async (time: number) => {
    if (Platform.OS !== 'web') {
      try {
        if (playerType === 'expo-av' && expoAVVideoRef.current) {
          await expoAVVideoRef.current.setPositionAsync(time * 1000);
        } else if (playerType === 'expo-video' && expoVideoPlayer) {
          expoVideoPlayer.currentTime = time;
        }
      } catch (error) {
        console.error('Error seeking:', error);
      }
    }
    setCurrentTime(time);
    showControlsTemporarily();
  };

  const handleSkipBack = () => {
    const newTime = Math.max(0, currentTime - 10);
    handleSeek(newTime);
  };

  const handleSkipForward = () => {
    const newTime = Math.min(duration, currentTime + 10);
    handleSeek(newTime);
  };

  const handleMuteToggle = async () => {
    if (Platform.OS !== 'web') {
      try {
        if (playerType === 'expo-av' && expoAVVideoRef.current) {
          await expoAVVideoRef.current.setIsMutedAsync(!isMuted);
        } else if (playerType === 'expo-video' && expoVideoPlayer) {
          expoVideoPlayer.muted = !isMuted;
          setIsMuted(!isMuted);
          return; // Early return to avoid double toggle
        }
      } catch (error) {
        console.error('Error toggling mute:', error);
        // Fallback to expo-video if expo-av fails
        if (playerType === 'expo-av') {
          setPlayerType('expo-video');
        }
      }
    }
    // Only toggle if not using expo-video (it already toggles above)
    if (playerType !== 'expo-video') {
      setIsMuted(!isMuted);
    }
    showControlsTemporarily();
  };

  const handleProgressBarPress = (event: any) => {
    if (!duration) return;
    const { locationX } = event.nativeEvent;
    const progressBarWidth = SCREEN_WIDTH - 40;
    const percent = locationX / progressBarWidth;
    const newTime = percent * duration;
    handleSeek(newTime);
  };

  const showControlsTemporarily = () => {
    setShowPlayerControls(true);
    if (controlsTimeoutRef.current) {
      clearTimeout(controlsTimeoutRef.current);
    }
    controlsTimeoutRef.current = setTimeout(() => {
      if (isPlaying) {
        setShowPlayerControls(false);
      }
    }, 3000);
  };

  const formatTime = (seconds: number): string => {
    if (!seconds || isNaN(seconds)) return '0:00';
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  useEffect(() => {
    return () => {
      if (controlsTimeoutRef.current) {
        clearTimeout(controlsTimeoutRef.current);
      }
    };
  }, []);

  // On web, use HTML5 video player (not WebView)
  if (Platform.OS === 'web') {
    console.log('🌐 Using native HTML5 video player for web');
    return renderWebPlayer();
  }
  
  // Log which player is being used on native platforms
  if (playerType === 'expo-av') {
    console.log('📱 Using Expo AV video player for mobile');
  } else if (playerType === 'expo-video') {
    console.log('📱 Using Expo Video player for mobile (fallback)');
  }

  // Native platform: expo-av with custom overlay controls
  return (
    <View style={styles.container}>
      <StatusBar hidden={isFullscreen} />
      
      {/* Small Persistent Progress Bar at Top */}
      <View style={styles.topProgressBarContainer}>
        <View style={styles.topProgressBar}>
          <View style={[styles.topProgressFill, { width: `${progress}%` }]} />
        </View>
      </View>
      
      {/* Video Player */}
      {renderNativePlayer()}
      
      {/* Custom Controls Overlay */}
      {showControls && (
        <TouchableOpacity
          style={styles.controlsOverlay}
          activeOpacity={1}
          onPress={showControlsTemporarily}
        >
          {/* Center Play Button */}
          {!isPlaying && (
            <TouchableOpacity
              style={styles.centerPlayButton}
              onPress={handlePlayPause}
              activeOpacity={0.8}
            >
              <Play size={48} color="#fff" />
            </TouchableOpacity>
          )}

          {/* Top Bar */}
          {showPlayerControls && (
            <LinearGradient
              colors={['rgba(0,0,0,0.7)', 'transparent']}
              style={styles.topBar}
            >
              <View style={styles.topBarContent}>
                {onClose && (
                  <TouchableOpacity
                    style={styles.closeButton}
                    onPress={onClose}
                    activeOpacity={0.7}
                  >
                    <X size={20} color="#fff" />
                  </TouchableOpacity>
                )}
                <Text style={styles.title} numberOfLines={1}>
                  {title}
                </Text>
                <View style={styles.placeholder} />
              </View>
            </LinearGradient>
          )}
          
          {/* Bottom Controls */}
          {showPlayerControls && (
            <LinearGradient
              colors={['transparent', 'rgba(0,0,0,0.85)']}
              style={styles.bottomControls}
            >
              {/* Progress Bar */}
              <TouchableOpacity
                style={styles.progressBarContainer}
                onPress={handleProgressBarPress}
                activeOpacity={1}
              >
                <View style={styles.progressBar}>
                  <View style={[styles.progressFill, { width: `${progress}%` }]} />
                </View>
              </TouchableOpacity>
              
              {/* Control Buttons */}
              <View style={styles.controlsRow}>
                <TouchableOpacity
                  style={styles.playPauseButton}
                  onPress={handlePlayPause}
                  activeOpacity={0.7}
                >
                  {isPlaying ? (
                    <Pause size={24} color="#fff" />
                  ) : (
                    <Play size={24} color="#fff" />
                  )}
                </TouchableOpacity>
                
                <TouchableOpacity
                  style={[styles.controlButton, { marginLeft: 12 }]}
                  onPress={handleSkipBack}
                  activeOpacity={0.7}
                >
                  <SkipBack size={20} color="#fff" />
                </TouchableOpacity>
                
                <View style={[styles.timeContainer, { marginHorizontal: 12 }]}>
                  <Text style={styles.timeText}>
                    {formatTime(currentTime)} / {formatTime(duration)}
                  </Text>
                </View>
                
                <TouchableOpacity
                  style={[styles.controlButton, { marginLeft: 12 }]}
                  onPress={handleMuteToggle}
                  activeOpacity={0.7}
                >
                  {isMuted ? (
                    <VolumeX size={20} color="#fff" />
                  ) : (
                    <Volume2 size={20} color="#fff" />
                  )}
                </TouchableOpacity>
              </View>
            </LinearGradient>
          )}
        </TouchableOpacity>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  webContainer: {
    flex: 1,
    width: '100%',
    height: '100%',
    backgroundColor: '#000',
  },
  container: {
    flex: 1,
    backgroundColor: '#000',
    overflow: 'hidden',
    isolation: 'isolate', // Isolate video player from external content
  },
  topProgressBarContainer: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    height: 3,
    zIndex: 1000,
    backgroundColor: 'rgba(255, 255, 255, 0.1)',
  },
  topProgressBar: {
    width: '100%',
    height: '100%',
    backgroundColor: 'transparent',
  },
  topProgressFill: {
    height: '100%',
    backgroundColor: '#5624d0',
    borderRadius: 0,
  },
  nativeContainer: {
    flex: 1,
    backgroundColor: '#000',
    overflow: 'hidden',
    isolation: 'isolate', // Isolate content to prevent external interference
  },
  video: {
    flex: 1,
  },
  webview: {
    flex: 1,
    backgroundColor: '#000',
  },
  loadingOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: 'rgba(0,0,0,0.7)',
  },
  loadingSpinner: {
    width: 50,
    height: 50,
    borderRadius: 25,
    backgroundColor: 'rgba(255,255,255,0.1)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    color: '#fff',
    marginTop: 12,
    fontSize: 16,
  },
  centerPlayButton: {
    position: 'absolute',
    top: '50%',
    left: '50%',
    marginTop: -40,
    marginLeft: -40,
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: 'rgba(0,0,0,0.6)',
    justifyContent: 'center',
    alignItems: 'center',
    zIndex: 5,
  },
  errorOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: 'rgba(0,0,0,0.9)',
    padding: 20,
  },
  errorText: {
    color: '#ff6b6b',
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 20,
  },
  retryButton: {
    backgroundColor: '#007bff',
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 8,
  },
  retryButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
  controlsOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    justifyContent: 'space-between',
  },
  topBar: {
    paddingTop: Platform.OS === 'ios' ? 50 : 20,
    paddingBottom: 16,
    paddingHorizontal: 20,
  },
  topBarContent: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
  },
  closeButton: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: 'rgba(255,255,255,0.1)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  title: {
    flex: 1,
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
    textAlign: 'center',
    marginHorizontal: 20,
  },
  placeholder: {
    width: 36,
  },
  bottomControls: {
    paddingBottom: Platform.OS === 'ios' ? 30 : 20,
    paddingHorizontal: 20,
    paddingTop: 20,
  },
  progressBarContainer: {
    marginBottom: 16,
  },
  progressBar: {
    height: 6,
    backgroundColor: 'rgba(255,255,255,0.2)',
    borderRadius: 3,
    overflow: 'hidden',
  },
  progressFill: {
    height: '100%',
    backgroundColor: '#5624d0',
    borderRadius: 3,
  },
  controlsRow: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  controlButton: {
    width: 40,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
    borderRadius: 4,
  },
  playPauseButton: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: 'rgba(255,255,255,0.2)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  timeContainer: {
    flex: 1,
    alignItems: 'center',
  },
  timeText: {
    color: '#fff',
    fontSize: 14,
    fontWeight: '500',
  },
});

