/**
 * Video Player Screen - Built-in video player with progress tracking
 * Supports both direct video URLs and YouTube videos
 */

import React, { useState, useEffect } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, ScrollView, Platform, Alert, ActivityIndicator } from 'react-native';
import { useLocalSearchParams, router } from 'expo-router';
import { ArrowLeft, Youtube, Clock, CheckCircle, Play, ExternalLink } from 'lucide-react-native';
import { useTheme } from '../../hooks/useTheme';
import { videoProgressTracker } from '../../utils/videoProgress';
import { useAuth } from '../../hooks/useAuth';
import VideoPlayer from '../../components/VideoPlayer';
import { WebView } from 'react-native-webview';

interface VideoData {
  id: string;
  title: string;
  url: string;
  videoUrl: string; // Direct video URL for native player
  isYouTube: boolean;
  youtubeId?: string;
  duration: number;
  courseId: string;
  courseTitle: string;
  thumbnailUrl?: string;
}

export default function VideoPlayerScreen() {
  const { colors } = useTheme();
  const { user } = useAuth();
  const params = useLocalSearchParams();
  
  // Get video details from navigation params
  const videoId = params.videoId as string || params.video_id as string || 'CBYHwZcbD-s';
  const courseId = params.courseId as string || params.course_id as string || '1';
  const courseTitle = params.courseTitle as string || 'Course';
  const lessonTitle = params.lessonTitle as string || params.title as string || 'Video Lesson';
  const videoUrl = params.url as string;
  
  const [videoData, setVideoData] = useState<VideoData | null>(null);
  const [videoProgress, setVideoProgress] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [showPlayer, setShowPlayer] = useState(false);
  const [resumeTime, setResumeTime] = useState(0);

  // Check if it's a YouTube video
  const isYouTubeVideo = (id: string) => {
    return id.length === 11 && /^[a-zA-Z0-9_-]{11}$/.test(id);
  };

  // Get video data
  useEffect(() => {
    const loadVideoData = async () => {
      try {
        setIsLoading(true);
        
        const isYouTube = isYouTubeVideo(videoId);
        let directVideoUrl = videoUrl;
        
        // For YouTube videos, we'll use embed
        // For direct videos, use the provided URL or construct from videoId
        if (!directVideoUrl && !isYouTube) {
          // If no URL provided and not YouTube, try to construct or use a sample
          directVideoUrl = `https://commondatastorage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4`;
        }

        const data: VideoData = {
          id: videoId,
          title: lessonTitle,
          url: isYouTube ? `https://www.youtube.com/watch?v=${videoId}` : directVideoUrl || '',
          videoUrl: directVideoUrl || '',
          isYouTube,
          youtubeId: isYouTube ? videoId : undefined,
          duration: 0, // Will be loaded from video
          courseId,
          courseTitle,
          thumbnailUrl: isYouTube ? `https://img.youtube.com/vi/${videoId}/hqdefault.jpg` : undefined,
        };

        setVideoData(data);

        // Load existing progress
        if (user?.id || true) { // Allow anonymous for now
          const progress = await videoProgressTracker.getVideoProgress(
            videoId,
            courseId,
            user?.id || 'anonymous'
          );
          if (progress) {
            setVideoProgress(progress);
            // Calculate resume time from saved current_time
            // Resume from saved position if video is not completed
            if (progress.current_time !== undefined && progress.current_time > 0 && !progress.completed) {
              // Use the saved current_time to resume playback
              setResumeTime(progress.current_time);
              console.log(`📹 Resuming video from ${progress.current_time.toFixed(1)}s (${progress.watched_percentage.toFixed(1)}% watched)`);
            } else if (progress.watched_percentage && progress.watched_percentage > 0 && progress.watched_percentage < 90) {
              // If no current_time but we have percentage and duration, calculate resume time
              // This is a fallback if current_time is not available
              setResumeTime(0);
            } else {
              setResumeTime(0);
            }
          }
        }
      } catch (error) {
        console.error('Error loading video data:', error);
        Alert.alert('Error', 'Failed to load video data');
      } finally {
        setIsLoading(false);
      }
    };

    loadVideoData();
  }, [videoId, courseId, user?.id]);

  // Render YouTube player (using iframe embed)
  const renderYouTubePlayer = () => {
    if (!videoData?.youtubeId) return null;

    // YouTube embed URL with all distractions disabled - focused learning mode
    // rel=0: No related videos at end
    // modestbranding=1: Minimal YouTube branding
    // iv_load_policy=3: Disable annotations/overlays
    // fs=1: Allow fullscreen (controlled by us)
    // cc_load_policy=0: No captions by default
    // showinfo=0: No video info overlays
    // mute=0: Don't auto-mute
    // loop=0: Don't loop (prevent distractions)
    const embedUrl = `https://www.youtube.com/embed/${videoData.youtubeId}?autoplay=1&playsinline=1&controls=1&rel=0&modestbranding=1&iv_load_policy=3&fs=1&cc_load_policy=0&mute=0&loop=0&enablejsapi=1`;
    
    // On web platform, use native HTML iframe directly
    if (Platform.OS === 'web') {
      return (
        <View style={styles.playerContainer}>
          <iframe
            src={embedUrl}
            style={{
              width: '100%',
              height: '100%',
              border: 'none',
            }}
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowFullScreen
          />
        </View>
      );
    }
    
    // On native platforms, use WebView
    const htmlContent = `
      <!DOCTYPE html>
      <html>
      <head>
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
          * { margin: 0; padding: 0; box-sizing: border-box; }
          body {
            background: #000;
            display: flex;
            align-items: center;
            justify-content: center;
            height: 100vh;
            overflow: hidden;
          }
          .video-container {
            position: relative;
            width: 100%;
            height: 100%;
          }
          iframe {
            width: 100%;
            height: 100%;
            border: none;
            pointer-events: auto;
          }
          /* Hide any external suggestions or ads */
          body::before,
          body::after,
          .ytp-endscreen-content,
          .ytp-ce-element,
          .ytp-pause-overlay-container {
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
          }
        </style>
      </head>
      <body>
        <div class="video-container">
          <iframe
            src="${embedUrl}"
            frameborder="0"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowfullscreen
          ></iframe>
        </div>
        <script>
          // Prevent navigation to other videos and focus on current video only
          (function() {
            // Override any click handlers that might navigate away
            document.addEventListener('click', function(e) {
              // Block clicks on related video elements if any escape through
              const target = e.target;
              if (target && (target.closest('.ytp-endscreen-content') || 
                             target.closest('.ytp-ce-element') ||
                             target.closest('[class*="related"]'))) {
                e.preventDefault();
                e.stopPropagation();
                e.stopImmediatePropagation();
                return false;
              }
            }, true); // Use capture phase to intercept early

            // Monitor iframe for any attempts to navigate away
            const iframe = document.querySelector('iframe');
            if (iframe) {
              // Set sandbox attributes via postMessage if possible
              try {
                iframe.contentWindow.postMessage('{"event":"command","func":"disableRelatedVideos","args":""}', '*');
              } catch(e) {
                // Cross-origin restrictions - this is expected
              }
            }

            // Track YouTube video progress (limited due to iframe restrictions)
            let lastUpdate = 0;
            setInterval(() => {
              const now = Date.now();
              if (now - lastUpdate > 10000) { // Update every 10 seconds
                window.ReactNativeWebView?.postMessage(JSON.stringify({
                  type: 'youtube_progress',
                  timestamp: now
                }));
                lastUpdate = now;
              }
            }, 10000);
          })();
        </script>
      </body>
      </html>
    `;

    return (
      <View style={styles.playerContainer}>
        <WebView
          source={{ html: htmlContent }}
          style={styles.webview}
          javaScriptEnabled={true}
          allowsFullscreenVideo={true}
          onMessage={(event) => {
            try {
              const data = JSON.parse(event.nativeEvent.data);
              if (data.type === 'youtube_progress' && videoData) {
                // Track that user is watching (limited tracking for YouTube)
                videoProgressTracker.updateProgress(
                  Date.now() / 1000, // Approximate
                  videoData.duration || 300, // Default 5 minutes if unknown
                  videoData.id,
                  videoData.courseId,
                  user?.id || 'anonymous'
                );
              }
            } catch (error) {
              console.error('Error parsing YouTube message:', error);
            }
          }}
        />
      </View>
    );
  };

  // Render direct video player
  const renderDirectVideoPlayer = () => {
    if (!videoData || !videoData.videoUrl) return null;

    return (
      <VideoPlayer
        videoUrl={videoData.videoUrl}
        videoId={videoData.id}
        courseId={videoData.courseId}
        title={videoData.title}
        thumbnailUrl={videoData.thumbnailUrl}
        autoPlay={showPlayer}
        showControls={true}
        startTime={resumeTime}
        onClose={() => setShowPlayer(false)}
      />
    );
  };

  if (isLoading) {
    return (
      <View style={[styles.container, { backgroundColor: colors.background }]}>
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color={colors.primary} />
          <Text style={[styles.loadingText, { color: colors.text }]}>Loading video...</Text>
        </View>
      </View>
    );
  }

  if (!videoData) {
    return (
      <View style={[styles.container, { backgroundColor: colors.background }]}>
        <View style={styles.errorContainer}>
          <Text style={[styles.errorText, { color: colors.text }]}>Video not found</Text>
          <TouchableOpacity
            style={[styles.backButton, { backgroundColor: colors.primary }]}
            onPress={() => router.back()}
          >
            <Text style={styles.backButtonText}>Go Back</Text>
          </TouchableOpacity>
        </View>
      </View>
    );
  }

  // Show player if user has clicked play
  if (showPlayer) {
    return (
      <View style={styles.fullscreenContainer}>
        {videoData.isYouTube ? renderYouTubePlayer() : renderDirectVideoPlayer()}
      </View>
    );
  }

  // Show video info and play button
  return (
    <View style={[styles.container, { backgroundColor: colors.background }]}>
      {/* Header */}
      <View style={[styles.header, { backgroundColor: colors.surface, borderBottomColor: colors.border }]}>
        <TouchableOpacity 
          style={styles.headerBackButton}
          onPress={() => router.back()}
        >
          <ArrowLeft size={24} color={colors.text} />
        </TouchableOpacity>
        <View style={styles.headerTextContainer}>
          <Text style={[styles.courseTitle, { color: colors.text }]} numberOfLines={1}>
            {videoData.courseTitle}
          </Text>
          <Text style={[styles.lessonTitle, { color: colors.textSecondary }]} numberOfLines={1}>
            {videoData.title}
          </Text>
        </View>
      </View>
      
      {/* Video Thumbnail & Play Button */}
      <View style={styles.videoContainer}>
        <View style={styles.thumbnailContainer}>
          {videoData.isYouTube && (
            <View style={styles.youtubeIconContainer}>
              <Youtube size={64} color="#FF0000" fill="#FF0000" />
            </View>
          )}
          
          <Text style={[styles.videoTitle, { color: colors.text }]}>{videoData.title}</Text>
          <Text style={[styles.videoSubtitle, { color: colors.textSecondary }]}>{videoData.courseTitle}</Text>
          
          {/* Progress Display */}
          {videoProgress && (
            <View style={styles.progressContainer}>
              <View style={styles.progressInfo}>
                <Clock size={16} color={colors.primary} />
                <Text style={[styles.progressText, { color: colors.text }]}>
                  {videoProgress.completed 
                    ? 'Completed' 
                    : `${(videoProgress.watched_percentage || 0).toFixed(1)}% watched`
                  }
                </Text>
                {videoProgress.completed && (
                  <CheckCircle size={16} color="#10b981" />
                )}
              </View>
              {!videoProgress.is_completed && (
                <View style={[styles.progressBarContainer, { backgroundColor: colors.border }]}>
                  <View 
                    style={[
                      styles.progressBar, 
                      { 
                        width: `${videoProgress.watched_percentage || 0}%`,
                        backgroundColor: colors.primary
                      }
                    ]} 
                  />
                </View>
              )}
            </View>
          )}
          
          <TouchableOpacity 
            style={[styles.playButton, { backgroundColor: videoData.isYouTube ? '#FF0000' : colors.primary }]}
            onPress={() => {
              setShowPlayer(true);
              // Track video start
              videoProgressTracker.startTracking(
                videoData.id,
                videoData.courseId,
                user?.id || 'anonymous',
                videoData.duration
              );
            }}
          >
            <Play size={32} color="#ffffff" fill="#ffffff" />
            <Text style={styles.playButtonText}>
              {videoProgress?.completed ? 'Rewatch Video' : 'Play Video'}
            </Text>
          </TouchableOpacity>
          
          {videoData.isYouTube && (
            <TouchableOpacity 
              style={styles.linkButton}
              onPress={() => {
                // Open in YouTube app/browser as fallback
                const url = `https://www.youtube.com/watch?v=${videoData.youtubeId}`;
                // You can use Linking.openURL(url) here if needed
              }}
            >
              <ExternalLink size={20} color={colors.primary} />
              <Text style={[styles.linkButtonText, { color: colors.primary }]}>Open in YouTube</Text>
            </TouchableOpacity>
          )}
        </View>
      </View>
      
      {/* Course Content */}
      <ScrollView style={[styles.contentContainer, { backgroundColor: colors.background }]}>
        <View style={[styles.section, { borderBottomColor: colors.border }]}>
          <Text style={[styles.sectionTitle, { color: colors.text }]}>📚 About This Lesson</Text>
          <Text style={[styles.sectionText, { color: colors.textSecondary }]}>
            {videoData.isYouTube 
              ? `Watch this video lesson to learn ${videoData.title}. The video will play in the built-in player.`
              : `This video lesson covers ${videoData.title}. You can play, pause, and track your progress.`
            }
          </Text>
        </View>
        
        <View style={[styles.section, { borderBottomColor: colors.border }]}>
          <Text style={[styles.sectionTitle, { color: colors.text }]}>💡 Tips</Text>
          <View style={styles.listItem}>
            <Text style={[styles.bullet, { color: colors.primary }]}>•</Text>
            <Text style={[styles.listText, { color: colors.textSecondary }]}>
              Your progress is automatically saved
            </Text>
          </View>
          <View style={styles.listItem}>
            <Text style={[styles.bullet, { color: colors.primary }]}>•</Text>
            <Text style={[styles.listText, { color: colors.textSecondary }]}>
              You can resume from where you left off
            </Text>
          </View>
          <View style={styles.listItem}>
            <Text style={[styles.bullet, { color: colors.primary }]}>•</Text>
            <Text style={[styles.listText, { color: colors.textSecondary }]}>
              Complete 90% to mark as finished
            </Text>
          </View>
        </View>
        
        <View style={styles.spacer} />
      </ScrollView>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  loadingText: {
    marginTop: 16,
    fontSize: 16,
  },
  errorContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  errorText: {
    fontSize: 18,
    marginBottom: 20,
  },
  header: {
    paddingTop: Platform.OS === 'ios' ? 50 : 20,
    paddingBottom: 16,
    paddingHorizontal: 20,
    flexDirection: 'row',
    alignItems: 'center',
    borderBottomWidth: 1,
  },
  headerBackButton: {
    marginRight: 16,
    padding: 8,
  },
  headerTextContainer: {
    flex: 1,
  },
  courseTitle: {
    fontSize: 16,
    fontWeight: '700',
    marginBottom: 4,
  },
  lessonTitle: {
    fontSize: 14,
  },
  videoContainer: {
    width: '100%',
  },
  thumbnailContainer: {
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 40,
    paddingHorizontal: 20,
  },
  youtubeIconContainer: {
    marginBottom: 20,
  },
  videoTitle: {
    fontSize: 20,
    fontWeight: '700',
    textAlign: 'center',
    marginBottom: 8,
  },
  videoSubtitle: {
    fontSize: 16,
    textAlign: 'center',
    marginBottom: 32,
  },
  progressContainer: {
    marginVertical: 16,
    paddingHorizontal: 20,
    width: '100%',
  },
  progressInfo: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    gap: 8,
    marginBottom: 8,
  },
  progressText: {
    fontSize: 14,
    fontWeight: '600',
  },
  progressBarContainer: {
    height: 6,
    borderRadius: 3,
    overflow: 'hidden',
  },
  progressBar: {
    height: '100%',
    borderRadius: 3,
  },
  playButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 16,
    paddingHorizontal: 32,
    borderRadius: 28,
    gap: 12,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 8,
    elevation: 8,
  },
  playButtonText: {
    fontSize: 18,
    fontWeight: '700',
    color: '#ffffff',
  },
  linkButton: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    paddingVertical: 12,
  },
  linkButtonText: {
    fontSize: 16,
    fontWeight: '600',
  },
  contentContainer: {
    flex: 1,
  },
  section: {
    padding: 20,
    borderBottomWidth: 1,
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '700',
    marginBottom: 12,
  },
  sectionText: {
    fontSize: 16,
    lineHeight: 24,
  },
  listItem: {
    flexDirection: 'row',
    marginBottom: 8,
    paddingLeft: 8,
  },
  bullet: {
    fontSize: 16,
    marginRight: 12,
    fontWeight: '700',
  },
  listText: {
    flex: 1,
    fontSize: 16,
    lineHeight: 24,
  },
  spacer: {
    height: 40,
  },
  fullscreenContainer: {
    flex: 1,
    backgroundColor: '#000',
  },
  playerContainer: {
    flex: 1,
    backgroundColor: '#000',
  },
  youtubeProgressBarContainer: {
    position: 'absolute',
    top: 0,
    left: 0,
    right: 0,
    height: 3,
    zIndex: 1000,
    backgroundColor: 'rgba(255, 255, 255, 0.1)',
  },
  youtubeProgressBar: {
    width: '100%',
    height: '100%',
    backgroundColor: 'transparent',
  },
  youtubeProgressFill: {
    height: '100%',
    width: '0%',
    backgroundColor: '#FF0000',
    borderRadius: 0,
  },
  webview: {
    flex: 1,
    backgroundColor: '#000',
  },
  backButton: {
    paddingHorizontal: 24,
    paddingVertical: 12,
    borderRadius: 8,
  },
  backButtonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
});
