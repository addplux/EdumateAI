/**
 * Udemy-style Web Video Player (for web platform)
 * Professional HTML5 video player with custom controls
 * Design inspired by Udemy's video player
 */

import React, { useState, useRef, useEffect, useCallback } from 'react';
import { View, StyleSheet, Platform } from 'react-native';
import { videoProgressTracker } from '../utils/videoProgress';
import { useAuth } from '../hooks/useAuth';
import { getMuxThumbnailUrl, extractMuxPlaybackId, isMuxVideo } from '../utils/muxVideo';

interface WebVideoPlayerNativeProps {
  videoUrl: string;
  videoId: string;
  courseId: string;
  title?: string;
  thumbnailUrl?: string;
  onClose?: () => void;
  autoPlay?: boolean;
  showControls?: boolean;
  startTime?: number;
  onComplete?: () => void;
}

export default function WebVideoPlayerNative({
  videoUrl,
  videoId,
  courseId,
  title = 'Video Player',
  thumbnailUrl,
  onClose,
  autoPlay = false,
  showControls = true,
  startTime = 0,
  onComplete
}: WebVideoPlayerNativeProps) {
  const { user } = useAuth();
  const videoRef = useRef<HTMLVideoElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const progressBarRef = useRef<HTMLDivElement>(null);
  const volumeSliderRef = useRef<HTMLDivElement>(null);
  const controlsTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const lastProgressUpdate = useRef<number>(0);
  const hlsRef = useRef<any>(null);
  const userId = user?.id || 'anonymous';

  // Detect if this is a Mux video (HLS stream)
  const isMuxVideoUrl = isMuxVideo(videoUrl);
  const isHLSVideo = videoUrl.includes('.m3u8');
  
  // Auto-generate Mux thumbnail if not provided
  const finalThumbnailUrl = thumbnailUrl || (isMuxVideoUrl ? (() => {
    const playbackId = extractMuxPlaybackId(videoUrl);
    return playbackId ? getMuxThumbnailUrl(playbackId) : thumbnailUrl;
  })() : thumbnailUrl);

  const [isPlaying, setIsPlaying] = useState(autoPlay);
  const [isLoading, setIsLoading] = useState(true);
  const [currentTime, setCurrentTime] = useState(startTime);
  const [duration, setDuration] = useState(0);
  const [volume, setVolume] = useState(0.8);
  const [isMuted, setIsMuted] = useState(false);
  const [showPlayerControls, setShowPlayerControls] = useState(true);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [playbackRate, setPlaybackRate] = useState(1.0);
  const [buffered, setBuffered] = useState(0);
  const [showSettings, setShowSettings] = useState(false);
  const [hoverTime, setHoverTime] = useState<number | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Initialize video tracking
  useEffect(() => {
    const initializeVideo = async () => {
      try {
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
  }, [videoId, courseId, userId, duration]);

  // Update progress tracking
  const updateProgressTracking = useCallback(async (current: number, total: number) => {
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
      
      const completionPercentage = (current / total) * 100;
      if (completionPercentage >= 90) {
        await videoProgressTracker.markVideoCompleted(videoId, courseId, userId);
        onComplete?.();
      }
    } catch (error) {
      console.error('Error updating progress:', error);
    }
  }, [videoId, courseId, userId, onComplete]);

  // Format time helper
  const formatTime = (seconds: number): string => {
    if (!seconds || isNaN(seconds)) return '0:00';
    const hours = Math.floor(seconds / 3600);
    const mins = Math.floor((seconds % 3600) / 60);
    const secs = Math.floor(seconds % 60);
    
    if (hours > 0) {
      return `${hours}:${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
    }
    return `${mins}:${secs.toString().padStart(2, '0')}`;
  };

  // Show/hide controls with auto-hide
  const showControlsTemporarily = useCallback(() => {
    setShowPlayerControls(true);
    if (controlsTimeoutRef.current) {
      clearTimeout(controlsTimeoutRef.current);
    }
    if (isPlaying) {
      controlsTimeoutRef.current = setTimeout(() => {
        if (isPlaying && !isDragging) {
          setShowPlayerControls(false);
        }
      }, 3000);
    }
  }, [isPlaying, isDragging]);

  // Initialize HLS.js for Mux/HLS videos (for non-Safari browsers)
  useEffect(() => {
    if (!isHLSVideo || !videoRef.current) return;

    const video = videoRef.current;
    
    // Check if browser supports HLS natively (Safari)
    const canPlayHLS = video.canPlayType('application/vnd.apple.mpegurl') || 
                       video.canPlayType('application/x-mpegURL');

    // Load HLS.js for non-Safari browsers
    if (!canPlayHLS) {
      // Dynamically load HLS.js library
      const script = document.createElement('script');
      script.src = 'https://cdn.jsdelivr.net/npm/hls.js@latest';
      script.async = true;
      
      script.onload = () => {
        if ((window as any).Hls && (window as any).Hls.isSupported()) {
          const hls = new (window as any).Hls({
            enableWorker: true,
            lowLatencyMode: false,
            backBufferLength: 90,
          });
          
          hls.loadSource(videoUrl);
          hls.attachMedia(video);
          
          hls.on((window as any).Hls.Events.MANIFEST_PARSED, () => {
            setIsLoading(false);
            if (startTime > 0) {
              video.currentTime = startTime;
              setCurrentTime(startTime);
            }
            if (autoPlay) {
              video.play().catch(console.error);
            }
          });

          hls.on((window as any).Hls.Events.ERROR, (event: any, data: any) => {
            console.error('HLS error:', data);
            if (data.fatal) {
              switch (data.type) {
                case (window as any).Hls.ErrorTypes.NETWORK_ERROR:
                  hls.startLoad();
                  break;
                case (window as any).Hls.ErrorTypes.MEDIA_ERROR:
                  hls.recoverMediaError();
                  break;
                default:
                  setError('Failed to load video stream');
                  setIsLoading(false);
                  break;
              }
            }
          });

          hlsRef.current = hls;
        }
      };

      script.onerror = () => {
        console.error('Failed to load HLS.js');
        setError('Failed to load video player. Please try again.');
        setIsLoading(false);
      };

      document.head.appendChild(script);

      return () => {
        if (hlsRef.current) {
          hlsRef.current.destroy();
          hlsRef.current = null;
        }
        if (script.parentNode) {
          script.parentNode.removeChild(script);
        }
      };
    } else {
      // Safari and other browsers with native HLS support
      // Set src only after removing any existing src (for proper HLS initialization)
      if (video.src) {
        video.removeAttribute('src');
        video.load();
      }
      video.src = videoUrl;
      
      const handleNativeHLSLoaded = () => {
        setIsLoading(false);
        if (startTime > 0) {
          video.currentTime = startTime;
          setCurrentTime(startTime);
        }
        if (autoPlay) {
          video.play().catch(console.error);
        }
        video.removeEventListener('loadedmetadata', handleNativeHLSLoaded);
      };
      
      video.addEventListener('loadedmetadata', handleNativeHLSLoaded);
      
      return () => {
        video.removeEventListener('loadedmetadata', handleNativeHLSLoaded);
      };
    }
  }, [isHLSVideo, videoUrl, startTime, autoPlay]);

  // Video event handlers (works for both regular and HLS videos)
  useEffect(() => {
    const video = videoRef.current;
    if (!video) return;

    // For HLS videos, wait for HLS.js to be initialized
    if (isHLSVideo && !hlsRef.current && !video.canPlayType('application/vnd.apple.mpegurl')) {
      // HLS.js is still loading, wait for it
      return;
    }

    const handleLoadedMetadata = () => {
      setDuration(video.duration);
      setIsLoading(false);
      if (startTime > 0 && !isHLSVideo) {
        // Wait a bit for video to be ready before seeking
        setTimeout(() => {
          if (videoRef.current) {
            videoRef.current.currentTime = startTime;
            setCurrentTime(startTime);
            console.log(`▶️ Resumed video to ${startTime.toFixed(1)}s on web`);
          }
        }, 200);
      }
    };

    const handleTimeUpdate = () => {
      setCurrentTime(video.currentTime);
      if (video.duration) {
        updateProgressTracking(video.currentTime, video.duration);
      }
    };

    const handleProgress = () => {
      if (video.buffered.length > 0 && video.duration) {
        const bufferedEnd = video.buffered.end(video.buffered.length - 1);
        const bufferedPercent = (bufferedEnd / video.duration) * 100;
        setBuffered(bufferedPercent);
      }
    };

    const handlePlay = () => {
      setIsPlaying(true);
      showControlsTemporarily();
    };

    const handlePause = () => {
      setIsPlaying(false);
      setShowPlayerControls(true);
    };

    const handleEnded = () => {
      setIsPlaying(false);
      setShowPlayerControls(true);
      updateProgressTracking(duration, duration);
      onComplete?.();
    };

    const handleWaiting = () => setIsLoading(true);
    const handleCanPlay = () => setIsLoading(false);

    const handleVolumeChange = () => {
      setVolume(video.volume);
      setIsMuted(video.muted);
    };

    const handleFullscreenChange = () => {
      setIsFullscreen(!!document.fullscreenElement);
    };

    video.addEventListener('loadedmetadata', handleLoadedMetadata);
    video.addEventListener('timeupdate', handleTimeUpdate);
    video.addEventListener('progress', handleProgress);
    video.addEventListener('play', handlePlay);
    video.addEventListener('pause', handlePause);
    video.addEventListener('ended', handleEnded);
    video.addEventListener('waiting', handleWaiting);
    video.addEventListener('canplay', handleCanPlay);
    video.addEventListener('volumechange', handleVolumeChange);
    document.addEventListener('fullscreenchange', handleFullscreenChange);

    // Set initial volume
    video.volume = volume;

    return () => {
      video.removeEventListener('loadedmetadata', handleLoadedMetadata);
      video.removeEventListener('timeupdate', handleTimeUpdate);
      video.removeEventListener('progress', handleProgress);
      video.removeEventListener('play', handlePlay);
      video.removeEventListener('pause', handlePause);
      video.removeEventListener('ended', handleEnded);
      video.removeEventListener('waiting', handleWaiting);
      video.removeEventListener('canplay', handleCanPlay);
      video.removeEventListener('volumechange', handleVolumeChange);
      document.removeEventListener('fullscreenchange', handleFullscreenChange);
      if (controlsTimeoutRef.current) {
        clearTimeout(controlsTimeoutRef.current);
      }
    };
  }, [startTime, duration, updateProgressTracking, onComplete, showControlsTemporarily, volume, isHLSVideo]);

  // Cleanup HLS on unmount
  useEffect(() => {
    return () => {
      if (hlsRef.current) {
        hlsRef.current.destroy();
        hlsRef.current = null;
      }
    };
  }, []);

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      const video = videoRef.current;
      if (!video || (e.target as HTMLElement).tagName === 'INPUT') return;

      switch (e.code) {
        case 'Space':
          e.preventDefault();
          togglePlayPause();
          break;
        case 'ArrowLeft':
          e.preventDefault();
          video.currentTime = Math.max(0, video.currentTime - 10);
          showControlsTemporarily();
          break;
        case 'ArrowRight':
          e.preventDefault();
          video.currentTime = Math.min(video.duration, video.currentTime + 10);
          showControlsTemporarily();
          break;
        case 'ArrowUp':
          e.preventDefault();
          video.volume = Math.min(1, video.volume + 0.1);
          showControlsTemporarily();
          break;
        case 'ArrowDown':
          e.preventDefault();
          video.volume = Math.max(0, video.volume - 0.1);
          showControlsTemporarily();
          break;
        case 'KeyM':
          e.preventDefault();
          toggleMute();
          break;
        case 'KeyF':
          e.preventDefault();
          toggleFullscreen();
          break;
        case 'KeyK':
          e.preventDefault();
          togglePlayPause();
          break;
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [showControlsTemporarily]);

  // Control functions
  const togglePlayPause = () => {
    const video = videoRef.current;
    if (!video) return;
    if (video.paused) {
      video.play();
    } else {
      video.pause();
    }
    showControlsTemporarily();
  };

  const handleSeek = (time: number) => {
    const video = videoRef.current;
    if (!video) return;
    video.currentTime = Math.max(0, Math.min(time, duration));
    showControlsTemporarily();
  };

  const skipBackward = () => {
    const video = videoRef.current;
    if (!video) return;
    handleSeek(currentTime - 10);
  };

  const skipForward = () => {
    const video = videoRef.current;
    if (!video) return;
    handleSeek(currentTime + 10);
  };

  const toggleMute = () => {
    const video = videoRef.current;
    if (!video) return;
    video.muted = !video.muted;
    showControlsTemporarily();
  };

  const handleVolumeChange = (e: React.MouseEvent<HTMLDivElement>) => {
    const video = videoRef.current;
    const slider = volumeSliderRef.current;
    if (!video || !slider) return;
    
    const rect = slider.getBoundingClientRect();
    const percent = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    video.volume = percent;
    video.muted = false;
    showControlsTemporarily();
  };

  const toggleFullscreen = () => {
    const container = containerRef.current;
    if (!container) return;

    if (!document.fullscreenElement) {
      container.requestFullscreen().catch(err => {
        console.error('Error entering fullscreen:', err);
      });
    } else {
      document.exitFullscreen();
    }
    showControlsTemporarily();
  };

  const changePlaybackRate = (rate: number) => {
    const video = videoRef.current;
    if (!video) return;
    video.playbackRate = rate;
    setPlaybackRate(rate);
    setShowSettings(false);
    showControlsTemporarily();
  };

  const handleProgressBarClick = (e: React.MouseEvent<HTMLDivElement>) => {
    const bar = progressBarRef.current;
    if (!bar || !duration) return;
    
    const rect = bar.getBoundingClientRect();
    const percent = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    handleSeek(percent * duration);
  };

  const handleProgressBarHover = (e: React.MouseEvent<HTMLDivElement>) => {
    const bar = progressBarRef.current;
    if (!bar || !duration) return;
    
    const rect = bar.getBoundingClientRect();
    const percent = Math.max(0, Math.min(1, (e.clientX - rect.left) / rect.width));
    setHoverTime(percent * duration);
  };

  const handleProgressBarLeave = () => {
    setHoverTime(null);
  };

  const progressPercent = duration ? (currentTime / duration) * 100 : 0;

  // Auto-play if requested
  useEffect(() => {
    if (autoPlay && videoRef.current) {
      setTimeout(() => {
        videoRef.current?.play().catch(console.error);
      }, 500);
    }
  }, [autoPlay]);

  return (
      <div
        ref={containerRef}
        style={styles.container as any}
        onMouseMove={showControlsTemporarily}
        onMouseLeave={() => {
          if (isPlaying) {
            setShowPlayerControls(false);
          }
        }}
        onClick={(e) => {
          if (e.target === containerRef.current || e.target === videoRef.current) {
            togglePlayPause();
          }
        }}
      >
        {/* Small Persistent Progress Bar at Top */}
        {isPlaying && duration > 0 && (
          <div
            style={{
              position: 'absolute',
              top: 0,
              left: 0,
              right: 0,
              height: '3px',
              zIndex: 1000,
              backgroundColor: 'rgba(255, 255, 255, 0.1)',
            }}
          >
            <div
              style={{
                width: '100%',
                height: '100%',
                backgroundColor: 'transparent',
              }}
            >
              <div
                style={{
                  height: '100%',
                  width: `${progressPercent}%`,
                  backgroundColor: '#5624d0',
                  borderRadius: 0,
                  transition: 'width 0.1s linear',
                }}
              />
            </div>
          </div>
        )}
      <video
        ref={videoRef}
        src={isHLSVideo ? undefined : videoUrl}
        style={styles.video as any}
        playsInline
        preload="metadata"
        poster={finalThumbnailUrl}
        controlsList="nodownload nofullscreen noremoteplayback"
        disablePictureInPicture
        disableRemotePlayback
      />

      {/* Loading Spinner */}
      {isLoading && !error && (
        <div style={styles.loadingSpinner as any}>
          <div style={styles.spinner as any}></div>
        </div>
      )}

      {/* Error Message */}
      {error && (
        <div style={styles.errorOverlay as any}>
          <div style={styles.errorContent as any}>
            <h3 style={styles.errorTitle as any}>Error Loading Video</h3>
            <p style={styles.errorMessage as any}>{error}</p>
            <button
              style={styles.retryButton as any}
              onClick={() => {
                setError(null);
                setIsLoading(true);
                const video = videoRef.current;
                if (video) {
                  if (isHLSVideo && hlsRef.current) {
                    // Reload HLS stream
                    hlsRef.current.loadSource(videoUrl);
                    hlsRef.current.startLoad();
                  } else {
                    video.load();
                  }
                }
              }}
            >
              Retry
            </button>
          </div>
        </div>
      )}

      {/* Center Play Button */}
      {!isPlaying && (
        <button
          style={styles.centerPlayButton as any}
          onClick={(e) => {
            e.stopPropagation();
            togglePlayPause();
          }}
          aria-label="Play"
        >
          <svg width="48" height="48" viewBox="0 0 48 48" fill="white">
            <path d="M18 14l12 10-12 10V14z" />
          </svg>
        </button>
      )}

      {/* Top Controls */}
      {showPlayerControls && (
        <div style={styles.topControls as any}>
          <div style={styles.topControlsContent as any}>
            {onClose && (
              <button
                style={styles.closeButton as any}
                onClick={onClose}
                aria-label="Close"
              >
                <svg width="20" height="20" viewBox="0 0 20 20" fill="white">
                  <path d="M15 5L5 15M5 5l10 10" stroke="white" strokeWidth="2" strokeLinecap="round" />
                </svg>
              </button>
            )}
            <div style={styles.title as any}>{title}</div>
            <div style={{ width: onClose ? '36px' : '0' }} />
          </div>
        </div>
      )}

      {/* Bottom Controls */}
      {showPlayerControls && (
        <div style={styles.bottomControls as any}>
          {/* Progress Bar */}
          <div
            ref={progressBarRef}
            style={styles.progressContainer as any}
            onClick={handleProgressBarClick}
            onMouseMove={handleProgressBarHover}
            onMouseLeave={handleProgressBarLeave}
          >
            <div style={styles.progressBarBackground as any}>
              <div
                style={{
                  ...styles.progressBarBuffer as any,
                  width: `${buffered}%`
                }}
              />
              <div
                style={{
                  ...styles.progressBarFill as any,
                  width: `${progressPercent}%`
                }}
              />
              {hoverTime !== null && (
                <div
                  style={{
                    ...styles.progressHover as any,
                    left: `${(hoverTime / duration) * 100}%`
                  }}
                >
                  {formatTime(hoverTime)}
                </div>
              )}
            </div>
          </div>

          {/* Control Buttons */}
          <div style={styles.controlsRow as any}>
            <button
              style={styles.playPauseButton as any}
              onClick={(e) => {
                e.stopPropagation();
                togglePlayPause();
              }}
              aria-label={isPlaying ? 'Pause' : 'Play'}
            >
              {isPlaying ? (
                <svg width="24" height="24" viewBox="0 0 24 24" fill="white">
                  <path d="M6 4h4v16H6V4zm8 0h4v16h-4V4z" />
                </svg>
              ) : (
                <svg width="24" height="24" viewBox="0 0 24 24" fill="white">
                  <path d="M8 5v14l11-7z" />
                </svg>
              )}
            </button>

            <button
              style={styles.controlButton as any}
              onClick={(e) => {
                e.stopPropagation();
                skipBackward();
              }}
              aria-label="Rewind 10 seconds"
            >
              <svg width="20" height="20" viewBox="0 0 20 20" fill="white">
                <path d="M4 4v12l8-6-8-6zm8 0v12l8-6-8-6z" />
              </svg>
            </button>

            <div style={styles.timeDisplay as any}>
              {formatTime(currentTime)} / {formatTime(duration)}
            </div>

            {/* Volume Control */}
            <div style={styles.volumeContainer as any}>
              <button
                style={styles.controlButton as any}
                onClick={(e) => {
                  e.stopPropagation();
                  toggleMute();
                }}
                aria-label={isMuted ? 'Unmute' : 'Mute'}
              >
                {isMuted || volume === 0 ? (
                  <svg width="20" height="20" viewBox="0 0 20 20" fill="white">
                    <path d="M13 8l4-4v12l-4-4H7V8h6z" />
                    <path d="M5 5l10 10" stroke="white" strokeWidth="1.5" strokeLinecap="round" />
                  </svg>
                ) : (
                  <svg width="20" height="20" viewBox="0 0 20 20" fill="white">
                    <path d="M5 7l4-4v14l-4-4H1V7h4zm14 3a7 7 0 01-2 5M15 9a4 4 0 01-1 3l-1-1a2 2 0 000-3l1-1c.5.5 1 1.5 1 2z" stroke="white" strokeWidth="1.5" fill="none" />
                  </svg>
                )}
              </button>
              <div
                ref={volumeSliderRef}
                style={styles.volumeSlider as any}
                onClick={(e) => {
                  e.stopPropagation();
                  handleVolumeChange(e);
                }}
                onMouseEnter={() => setShowPlayerControls(true)}
              >
                <div style={styles.volumeSliderTrack as any}>
                  <div
                    style={{
                      ...styles.volumeSliderFill as any,
                      width: `${(isMuted ? 0 : volume) * 100}%`
                    }}
                  />
                </div>
              </div>
            </div>

            {/* Settings Menu */}
            <div style={styles.settingsContainer as any}>
              <button
                style={styles.controlButton as any}
                onClick={(e) => {
                  e.stopPropagation();
                  setShowSettings(!showSettings);
                }}
                aria-label="Settings"
              >
                <svg width="20" height="20" viewBox="0 0 20 20" fill="white">
                  <circle cx="10" cy="10" r="1.5" fill="white" />
                  <circle cx="10" cy="4" r="1.5" fill="white" />
                  <circle cx="10" cy="16" r="1.5" fill="white" />
                  <path d="M10 2v3M10 15v3M10 8v4" stroke="white" strokeWidth="1.5" />
                </svg>
              </button>
              {showSettings && (
                <div style={styles.settingsDropdown as any}>
                  <div style={styles.settingsHeader as any}>
                    Playback Speed
                    <span style={styles.currentSpeed as any}>{playbackRate}x</span>
                  </div>
                  {[0.5, 0.75, 1, 1.25, 1.5, 1.75, 2].map((rate) => (
                    <button
                      key={rate}
                      style={{
                        ...styles.speedOption as any,
                        ...(playbackRate === rate ? styles.speedOptionActive as any : {})
                      }}
                      onClick={(e) => {
                        e.stopPropagation();
                        changePlaybackRate(rate);
                      }}
                    >
                      {rate}x
                    </button>
                  ))}
                </div>
              )}
            </div>

            <button
              style={styles.controlButton as any}
              onClick={(e) => {
                e.stopPropagation();
                toggleFullscreen();
              }}
              aria-label={isFullscreen ? 'Exit fullscreen' : 'Enter fullscreen'}
            >
              {isFullscreen ? (
                <svg width="20" height="20" viewBox="0 0 20 20" fill="white">
                  <path d="M7 7h6v6H7V7zm8-4v3h3V3h-3zm0 14v-3h3v3h-3zM5 3v3H2V3h3zm0 14H2v-3h3v3z" />
                </svg>
              ) : (
                <svg width="20" height="20" viewBox="0 0 20 20" fill="white">
                  <path d="M7 3H3v4h4V3zm10 0h-4v4h4V3zM7 17H3v-4h4v4zm10-4h-4v4h4v-4z" />
                </svg>
              )}
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

const styles = StyleSheet.create({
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
  container: {
    position: 'relative',
    width: '100%',
    height: '100vh',
    backgroundColor: '#000',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    overflow: 'hidden',
    cursor: 'pointer',
    isolation: 'isolate', // Create stacking context to isolate content
  } as any,
  video: {
    width: '100%',
    height: '100%',
    objectFit: 'contain',
    outline: 'none',
  } as any,
  loadingSpinner: {
    position: 'absolute',
    top: '50%',
    left: '50%',
    transform: 'translate(-50%, -50%)',
    zIndex: 10,
  } as any,
  spinner: {
    width: '50px',
    height: '50px',
    border: '4px solid rgba(255,255,255,0.2)',
    borderTop: '4px solid #5624d0',
    borderRadius: '50%',
    animation: 'spin 1s linear infinite',
  } as any,
  centerPlayButton: {
    position: 'absolute',
    top: '50%',
    left: '50%',
    transform: 'translate(-50%, -50%)',
    width: '80px',
    height: '80px',
    borderRadius: '50%',
    background: 'rgba(0,0,0,0.6)',
    border: 'none',
    cursor: 'pointer',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    zIndex: 5,
    transition: 'all 0.3s ease',
  } as any,
  topControls: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    background: 'linear-gradient(to bottom, rgba(0,0,0,0.7) 0%, transparent 100%)',
    padding: '20px',
    zIndex: 10,
  } as any,
  topControlsContent: {
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
  } as any,
  closeButton: {
    background: 'rgba(255,255,255,0.1)',
    border: 'none',
    width: '36px',
    height: '36px',
    borderRadius: '50%',
    cursor: 'pointer',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    transition: 'background 0.2s',
  } as any,
  title: {
    color: '#fff',
    fontSize: '16px',
    fontWeight: 600,
    flex: 1,
    textAlign: 'center',
    whiteSpace: 'nowrap',
    overflow: 'hidden',
    textOverflow: 'ellipsis',
    margin: '0 20px',
  } as any,
  bottomControls: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    background: 'linear-gradient(to top, rgba(0,0,0,0.85) 0%, transparent 100%)',
    padding: '20px',
    zIndex: 10,
  } as any,
  progressContainer: {
    marginBottom: '16px',
    cursor: 'pointer',
  } as any,
  progressBarBackground: {
    position: 'relative',
    height: '6px',
    background: 'rgba(255,255,255,0.2)',
    borderRadius: '3px',
    transition: 'height 0.2s',
  } as any,
  progressBarBuffer: {
    position: 'absolute',
    top: 0,
    left: 0,
    height: '100%',
    background: 'rgba(255,255,255,0.3)',
    borderRadius: '3px',
  } as any,
  progressBarFill: {
    position: 'absolute',
    top: 0,
    left: 0,
    height: '100%',
    background: '#5624d0',
    borderRadius: '3px',
    transition: 'width 0.1s linear',
  } as any,
  progressHover: {
    position: 'absolute',
    top: '-35px',
    transform: 'translateX(-50%)',
    background: 'rgba(0,0,0,0.9)',
    color: '#fff',
    padding: '6px 10px',
    borderRadius: '4px',
    fontSize: '12px',
    whiteSpace: 'nowrap',
    pointerEvents: 'none',
  } as any,
  controlsRow: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
  } as any,
  playPauseButton: {
    background: 'rgba(255,255,255,0.2)',
    border: 'none',
    width: '48px',
    height: '48px',
    borderRadius: '50%',
    cursor: 'pointer',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    transition: 'background 0.2s',
  } as any,
  controlButton: {
    background: 'transparent',
    border: 'none',
    width: '40px',
    height: '40px',
    cursor: 'pointer',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    borderRadius: '4px',
    transition: 'background 0.2s',
  } as any,
  timeDisplay: {
    color: '#fff',
    fontSize: '14px',
    fontWeight: 500,
    minWidth: '120px',
    textAlign: 'center',
  } as any,
  volumeContainer: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    position: 'relative',
  } as any,
  volumeSlider: {
    width: '80px',
    height: '4px',
    cursor: 'pointer',
    display: 'flex',
    alignItems: 'center',
  } as any,
  volumeSliderTrack: {
    width: '100%',
    height: '4px',
    background: 'rgba(255,255,255,0.3)',
    borderRadius: '2px',
    position: 'relative',
  } as any,
  volumeSliderFill: {
    position: 'absolute',
    top: 0,
    left: 0,
    height: '100%',
    background: '#5624d0',
    borderRadius: '2px',
  } as any,
  settingsContainer: {
    position: 'relative',
  } as any,
  settingsDropdown: {
    position: 'absolute',
    bottom: '50px',
    right: 0,
    background: 'rgba(0,0,0,0.95)',
    borderRadius: '8px',
    padding: '8px 0',
    minWidth: '200px',
    boxShadow: '0 4px 12px rgba(0,0,0,0.5)',
    zIndex: 20,
  } as any,
  settingsHeader: {
    padding: '12px 20px',
    color: '#fff',
    fontSize: '14px',
    fontWeight: 600,
    display: 'flex',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderBottom: '1px solid rgba(255,255,255,0.1)',
  } as any,
  currentSpeed: {
    color: '#5624d0',
    fontWeight: 600,
  } as any,
  speedOption: {
    padding: '8px 20px',
    color: '#fff',
    fontSize: '14px',
    background: 'transparent',
    border: 'none',
    width: '100%',
    textAlign: 'left',
    cursor: 'pointer',
    transition: 'background 0.2s',
  } as any,
  speedOptionActive: {
    color: '#5624d0',
    fontWeight: 600,
  } as any,
  errorOverlay: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    bottom: 0,
    backgroundColor: 'rgba(0,0,0,0.9)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    zIndex: 100,
  } as any,
  errorContent: {
    textAlign: 'center',
    padding: '40px',
    maxWidth: '500px',
  } as any,
  errorTitle: {
    color: '#fff',
    fontSize: '24px',
    fontWeight: 600,
    marginBottom: '16px',
    margin: '0 0 16px 0',
  } as any,
  errorMessage: {
    color: 'rgba(255,255,255,0.7)',
    fontSize: '16px',
    marginBottom: '24px',
    margin: '0 0 24px 0',
    lineHeight: '1.5',
  } as any,
  retryButton: {
    background: '#5624d0',
    color: '#fff',
    border: 'none',
    padding: '12px 32px',
    borderRadius: '8px',
    fontSize: '16px',
    fontWeight: 600,
    cursor: 'pointer',
    transition: 'background 0.2s',
  } as any,
});

// Add CSS animation
if (typeof document !== 'undefined') {
  const style = document.createElement('style');
  style.textContent = `
    @keyframes spin {
      0% { transform: rotate(0deg); }
      100% { transform: rotate(360deg); }
    }
    .controlButton:hover {
      background: rgba(255,255,255,0.1) !important;
    }
    .playPauseButton:hover {
      background: rgba(255,255,255,0.3) !important;
    }
    .closeButton:hover {
      background: rgba(255,255,255,0.2) !important;
    }
    .centerPlayButton:hover {
      background: rgba(0,0,0,0.8) !important;
      transform: translate(-50%, -50%) scale(1.1) !important;
    }
    .speedOption:hover {
      background: rgba(255,255,255,0.1) !important;
    }
    .progressContainer:hover .progressBarBackground {
      height: 8px !important;
    }
    .retryButton:hover {
      background: #4a1fb8 !important;
    }
  `;
  document.head.appendChild(style);
}
