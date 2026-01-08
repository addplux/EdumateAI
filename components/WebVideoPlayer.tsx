/**
 * Professional Web Video Player (Udemy-style)
 * Custom HTML5 video player with advanced controls
 * Optimized for web platform
 */

import React, { useState, useRef, useEffect, useCallback } from 'react';
import { View, StyleSheet, Dimensions, Platform } from 'react-native';
import { WebView } from 'react-native-webview';
import { videoProgressTracker } from '../utils/videoProgress';
import { useAuth } from '../hooks/useAuth';

const { width: SCREEN_WIDTH, height: SCREEN_HEIGHT } = Dimensions.get('window');

interface WebVideoPlayerProps {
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

export default function WebVideoPlayer({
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
}: WebVideoPlayerProps) {
  const { user } = useAuth();
  const webViewRef = useRef<WebView>(null);
  const userId = user?.id || 'anonymous';
  const lastProgressUpdate = useRef<number>(0);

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

  // Start tracking when component mounts
  useEffect(() => {
    const initializeVideo = async () => {
      try {
        await videoProgressTracker.startTracking(
          videoId,
          courseId,
          userId,
          0
        );
      } catch (error) {
        console.error('Error initializing video tracking:', error);
      }
    };

    if (videoId && courseId) {
      initializeVideo();
    }
  }, [videoId, courseId, userId]);

  const htmlContent = `
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>${title}</title>
      <style>
        * {
          margin: 0;
          padding: 0;
          box-sizing: border-box;
        }

        body {
          font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
          background: #000;
          overflow: hidden;
          user-select: none;
        }

        .video-wrapper {
          position: relative;
          width: 100vw;
          height: 100vh;
          background: #000;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        video {
          width: 100%;
          height: 100%;
          object-fit: contain;
          outline: none;
        }

        .player-overlay {
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          pointer-events: none;
        }

        .top-controls {
          position: absolute;
          top: 0;
          left: 0;
          right: 0;
          background: linear-gradient(to bottom, rgba(0,0,0,0.7) 0%, transparent 100%);
          padding: 20px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          opacity: 0;
          transition: opacity 0.3s ease;
          pointer-events: auto;
        }

        .top-controls.visible {
          opacity: 1;
        }

        .video-title {
          color: #fff;
          font-size: 16px;
          font-weight: 600;
          flex: 1;
          margin: 0 20px;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }

        .close-btn {
          background: rgba(255,255,255,0.1);
          border: none;
          color: #fff;
          width: 36px;
          height: 36px;
          border-radius: 50%;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 20px;
          transition: background 0.2s;
        }

        .close-btn:hover {
          background: rgba(255,255,255,0.2);
        }

        .bottom-controls {
          position: absolute;
          bottom: 0;
          left: 0;
          right: 0;
          background: linear-gradient(to top, rgba(0,0,0,0.85) 0%, transparent 100%);
          padding: 20px;
          opacity: 0;
          transition: opacity 0.3s ease;
          pointer-events: auto;
        }

        .bottom-controls.visible {
          opacity: 1;
        }

        .progress-container {
          position: relative;
          width: 100%;
          height: 6px;
          background: rgba(255,255,255,0.2);
          border-radius: 3px;
          margin-bottom: 16px;
          cursor: pointer;
          transition: height 0.2s;
        }

        .progress-container:hover {
          height: 8px;
        }

        .progress-bar {
          height: 100%;
          background: #5624d0;
          border-radius: 3px;
          position: relative;
          transition: width 0.1s linear;
        }

        .progress-hover {
          position: absolute;
          top: -40px;
          left: 0;
          background: rgba(0,0,0,0.9);
          color: #fff;
          padding: 6px 10px;
          border-radius: 4px;
          font-size: 12px;
          white-space: nowrap;
          opacity: 0;
          pointer-events: none;
          transform: translateX(-50%);
          transition: opacity 0.2s;
        }

        .progress-container:hover .progress-hover {
          opacity: 1;
        }

        .progress-buffer {
          position: absolute;
          top: 0;
          left: 0;
          height: 100%;
          background: rgba(255,255,255,0.3);
          border-radius: 3px;
          width: 0%;
        }

        .controls-row {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .control-btn {
          background: transparent;
          border: none;
          color: #fff;
          cursor: pointer;
          padding: 8px;
          border-radius: 4px;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: background 0.2s;
          font-size: 20px;
          width: 40px;
          height: 40px;
        }

        .control-btn:hover {
          background: rgba(255,255,255,0.1);
        }

        .play-pause-btn {
          background: rgba(255,255,255,0.2);
          width: 48px;
          height: 48px;
          border-radius: 50%;
          font-size: 24px;
        }

        .play-pause-btn:hover {
          background: rgba(255,255,255,0.3);
        }

        .time-display {
          color: #fff;
          font-size: 14px;
          font-weight: 500;
          min-width: 120px;
          text-align: center;
        }

        .volume-container {
          display: flex;
          align-items: center;
          gap: 8px;
          position: relative;
        }

        .volume-slider-wrapper {
          width: 0;
          overflow: hidden;
          transition: width 0.3s ease;
        }

        .volume-container:hover .volume-slider-wrapper {
          width: 80px;
        }

        .volume-slider {
          height: 4px;
          background: rgba(255,255,255,0.3);
          border-radius: 2px;
          cursor: pointer;
          position: relative;
        }

        .volume-bar {
          height: 100%;
          background: #5624d0;
          border-radius: 2px;
          width: 80%;
        }

        .settings-menu {
          position: relative;
        }

        .settings-btn {
          background: transparent;
          border: none;
          color: #fff;
          cursor: pointer;
          padding: 8px;
          border-radius: 4px;
          font-size: 18px;
          width: 40px;
          height: 40px;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .settings-btn:hover {
          background: rgba(255,255,255,0.1);
        }

        .settings-dropdown {
          position: absolute;
          bottom: 50px;
          right: 0;
          background: rgba(0,0,0,0.95);
          border-radius: 8px;
          padding: 8px 0;
          min-width: 200px;
          opacity: 0;
          visibility: hidden;
          transform: translateY(10px);
          transition: all 0.2s;
          box-shadow: 0 4px 12px rgba(0,0,0,0.5);
        }

        .settings-menu.active .settings-dropdown {
          opacity: 1;
          visibility: visible;
          transform: translateY(0);
        }

        .settings-item {
          padding: 12px 20px;
          color: #fff;
          cursor: pointer;
          display: flex;
          justify-content: space-between;
          align-items: center;
          font-size: 14px;
          transition: background 0.2s;
        }

        .settings-item:hover {
          background: rgba(255,255,255,0.1);
        }

        .settings-item.active {
          color: #5624d0;
        }

        .speed-options {
          display: flex;
          flex-direction: column;
          gap: 4px;
        }

        .speed-option {
          padding: 8px 20px;
          color: #fff;
          cursor: pointer;
          font-size: 14px;
          transition: background 0.2s;
        }

        .speed-option:hover {
          background: rgba(255,255,255,0.1);
        }

        .speed-option.active {
          color: #5624d0;
          font-weight: 600;
        }

        .fullscreen-btn {
          background: transparent;
          border: none;
          color: #fff;
          cursor: pointer;
          padding: 8px;
          border-radius: 4px;
          font-size: 18px;
          width: 40px;
          height: 40px;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .fullscreen-btn:hover {
          background: rgba(255,255,255,0.1);
        }

        .loading-spinner {
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          width: 50px;
          height: 50px;
          border: 4px solid rgba(255,255,255,0.2);
          border-top: 4px solid #5624d0;
          border-radius: 50%;
          animation: spin 1s linear infinite;
          z-index: 10;
        }

        @keyframes spin {
          0% { transform: translate(-50%, -50%) rotate(0deg); }
          100% { transform: translate(-50%, -50%) rotate(360deg); }
        }

        .error-message {
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          color: #fff;
          text-align: center;
          z-index: 10;
        }

        .error-message h3 {
          font-size: 18px;
          margin-bottom: 12px;
        }

        .error-message p {
          font-size: 14px;
          color: rgba(255,255,255,0.7);
          margin-bottom: 20px;
        }

        .retry-btn {
          background: #5624d0;
          color: #fff;
          border: none;
          padding: 12px 24px;
          border-radius: 6px;
          cursor: pointer;
          font-size: 14px;
          font-weight: 600;
          transition: background 0.2s;
        }

        .retry-btn:hover {
          background: #4a1fb8;
        }

        .center-play-btn {
          position: absolute;
          top: 50%;
          left: 50%;
          transform: translate(-50%, -50%);
          background: rgba(0,0,0,0.6);
          border: none;
          color: #fff;
          width: 80px;
          height: 80px;
          border-radius: 50%;
          cursor: pointer;
          font-size: 36px;
          display: flex;
          align-items: center;
          justify-content: center;
          transition: all 0.3s;
          z-index: 5;
        }

        .center-play-btn:hover {
          background: rgba(0,0,0,0.8);
          transform: translate(-50%, -50%) scale(1.1);
        }

        .center-play-btn.hidden {
          opacity: 0;
          pointer-events: none;
        }

        @media (max-width: 768px) {
          .volume-slider-wrapper {
            display: none;
          }

          .time-display {
            font-size: 12px;
            min-width: 100px;
          }

          .video-title {
            font-size: 14px;
          }
        }
      </style>
    </head>
    <body>
      <div class="video-wrapper" id="videoWrapper">
        <video 
          id="videoPlayer"
          src="${videoUrl}"
          preload="metadata"
          playsinline
          webkit-playsinline
          controlsList="nodownload nofullscreen noremoteplayback"
          disablePictureInPicture
          disableRemotePlayback
        ></video>

        <div class="player-overlay" id="playerOverlay">
          <!-- Top Controls -->
          <div class="top-controls" id="topControls">
            <div style="width: 36px;"></div>
            <div class="video-title">${title}</div>
            ${onClose ? '<button class="close-btn" id="closeBtn">✕</button>' : '<div style="width: 36px;"></div>'}
          </div>

          <!-- Center Play Button -->
          <button class="center-play-btn" id="centerPlayBtn">▶</button>

          <!-- Bottom Controls -->
          <div class="bottom-controls" id="bottomControls">
            <div class="progress-container" id="progressContainer">
              <div class="progress-buffer" id="progressBuffer"></div>
              <div class="progress-bar" id="progressBar">
                <div class="progress-hover" id="progressHover">0:00</div>
              </div>
            </div>

            <div class="controls-row">
              <button class="control-btn play-pause-btn" id="playPauseBtn">▶</button>
              
              <button class="control-btn" id="rewindBtn" title="Rewind 10s">⏪</button>
              
              <div class="time-display" id="timeDisplay">0:00 / 0:00</div>
              
              <div class="volume-container">
                <button class="control-btn" id="volumeBtn">🔊</button>
                <div class="volume-slider-wrapper">
                  <div class="volume-slider" id="volumeSlider">
                    <div class="volume-bar" id="volumeBar"></div>
                  </div>
                </div>
              </div>

              <div class="settings-menu" id="settingsMenu">
                <button class="settings-btn" id="settingsBtn" title="Settings">⚙</button>
                <div class="settings-dropdown">
                  <div class="settings-item">
                    <span>Playback Speed</span>
                    <span id="currentSpeed">1x</span>
                  </div>
                  <div class="speed-options" id="speedOptions">
                    <div class="speed-option active" data-speed="0.5">0.5x</div>
                    <div class="speed-option active" data-speed="0.75">0.75x</div>
                    <div class="speed-option active" data-speed="1">1x</div>
                    <div class="speed-option" data-speed="1.25">1.25x</div>
                    <div class="speed-option" data-speed="1.5">1.5x</div>
                    <div class="speed-option" data-speed="1.75">1.75x</div>
                    <div class="speed-option" data-speed="2">2x</div>
                  </div>
                </div>
              </div>

              <button class="control-btn fullscreen-btn" id="fullscreenBtn" title="Fullscreen">⛶</button>
            </div>
          </div>
        </div>

        <div class="loading-spinner" id="loadingSpinner"></div>
        <div class="error-message" id="errorMessage" style="display: none;">
          <h3>Error Loading Video</h3>
          <p>Please check your connection and try again.</p>
          <button class="retry-btn" id="retryBtn">Retry</button>
        </div>
      </div>

      <script>
        (function() {
          const video = document.getElementById('videoPlayer');
          const videoWrapper = document.getElementById('videoWrapper');
          const playerOverlay = document.getElementById('playerOverlay');
          const topControls = document.getElementById('topControls');
          const bottomControls = document.getElementById('bottomControls');
          const playPauseBtn = document.getElementById('playPauseBtn');
          const centerPlayBtn = document.getElementById('centerPlayBtn');
          const rewindBtn = document.getElementById('rewindBtn');
          const progressContainer = document.getElementById('progressContainer');
          const progressBar = document.getElementById('progressBar');
          const progressBuffer = document.getElementById('progressBuffer');
          const progressHover = document.getElementById('progressHover');
          const timeDisplay = document.getElementById('timeDisplay');
          const volumeBtn = document.getElementById('volumeBtn');
          const volumeSlider = document.getElementById('volumeSlider');
          const volumeBar = document.getElementById('volumeBar');
          const settingsMenu = document.getElementById('settingsMenu');
          const settingsBtn = document.getElementById('settingsBtn');
          const speedOptions = document.getElementById('speedOptions');
          const currentSpeed = document.getElementById('currentSpeed');
          const fullscreenBtn = document.getElementById('fullscreenBtn');
          const loadingSpinner = document.getElementById('loadingSpinner');
          const errorMessage = document.getElementById('errorMessage');
          const retryBtn = document.getElementById('retryBtn');
          const closeBtn = document.getElementById('closeBtn');

          let isPlaying = false;
          let isMuted = false;
          let currentVolume = 0.8;
          let playbackRate = 1.0;
          let hideControlsTimeout;
          let isDragging = false;
          let isFullscreen = false;

          // Initialize
          video.volume = currentVolume;
          volumeBar.style.width = (currentVolume * 100) + '%';

          // Format time helper
          function formatTime(seconds) {
            if (!seconds || isNaN(seconds)) return '0:00';
            const hours = Math.floor(seconds / 3600);
            const mins = Math.floor((seconds % 3600) / 60);
            const secs = Math.floor(seconds % 60);
            
            if (hours > 0) {
              return hours + ':' + (mins < 10 ? '0' : '') + mins + ':' + (secs < 10 ? '0' : '') + secs;
            }
            return mins + ':' + (secs < 10 ? '0' : '') + secs;
          }

          // Show/hide controls
          function showControls() {
            topControls.classList.add('visible');
            bottomControls.classList.add('visible');
            clearTimeout(hideControlsTimeout);
            if (isPlaying) {
              hideControlsTimeout = setTimeout(() => {
                if (isPlaying && !isDragging) {
                  topControls.classList.remove('visible');
                  bottomControls.classList.remove('visible');
                }
              }, 3000);
            }
          }

          function hideControls() {
            if (isPlaying && !isDragging) {
              topControls.classList.remove('visible');
              bottomControls.classList.remove('visible');
            }
          }

          // Video events
          video.addEventListener('loadstart', () => {
            loadingSpinner.style.display = 'block';
            errorMessage.style.display = 'none';
          });

          video.addEventListener('loadedmetadata', () => {
            loadingSpinner.style.display = 'none';
            ${startTime > 0 ? `video.currentTime = ${startTime};` : ''}
            updateTimeDisplay();
            sendMessage('loaded', { duration: video.duration });
          });

          video.addEventListener('canplay', () => {
            loadingSpinner.style.display = 'none';
          });

          video.addEventListener('waiting', () => {
            loadingSpinner.style.display = 'block';
          });

          video.addEventListener('playing', () => {
            loadingSpinner.style.display = 'none';
          });

          video.addEventListener('error', (e) => {
            loadingSpinner.style.display = 'none';
            errorMessage.style.display = 'block';
            console.error('Video error:', e);
          });

          video.addEventListener('play', () => {
            isPlaying = true;
            playPauseBtn.textContent = '⏸';
            centerPlayBtn.classList.add('hidden');
            sendMessage('play', { currentTime: video.currentTime, duration: video.duration });
          });

          video.addEventListener('pause', () => {
            isPlaying = false;
            playPauseBtn.textContent = '▶';
            centerPlayBtn.classList.remove('hidden');
            sendMessage('pause', { currentTime: video.currentTime, duration: video.duration });
          });

          video.addEventListener('timeupdate', () => {
            updateProgress();
            updateTimeDisplay();
            sendMessage('timeupdate', {
              currentTime: video.currentTime,
              duration: video.duration,
              progress: (video.currentTime / video.duration) * 100
            });
          });

          video.addEventListener('progress', () => {
            if (video.buffered.length > 0) {
              const bufferedEnd = video.buffered.end(video.buffered.length - 1);
              const bufferedPercent = (bufferedEnd / video.duration) * 100;
              progressBuffer.style.width = bufferedPercent + '%';
            }
          });

          video.addEventListener('ended', () => {
            isPlaying = false;
            playPauseBtn.textContent = '▶';
            centerPlayBtn.classList.remove('hidden');
            sendMessage('ended', { currentTime: video.currentTime, duration: video.duration });
          });

          video.addEventListener('volumechange', () => {
            currentVolume = video.volume;
            isMuted = video.muted;
            volumeBar.style.width = (currentVolume * 100) + '%';
            volumeBtn.textContent = isMuted || currentVolume === 0 ? '🔇' : '🔊';
          });

          // Update progress bar
          function updateProgress() {
            if (video.duration) {
              const percent = (video.currentTime / video.duration) * 100;
              progressBar.style.width = percent + '%';
            }
          }

          function updateTimeDisplay() {
            if (video.duration) {
              timeDisplay.textContent = formatTime(video.currentTime) + ' / ' + formatTime(video.duration);
            }
          }

          // Play/Pause
          function togglePlayPause() {
            if (video.paused) {
              video.play();
            } else {
              video.pause();
            }
            showControls();
          }

          playPauseBtn.addEventListener('click', togglePlayPause);
          centerPlayBtn.addEventListener('click', togglePlayPause);
          videoWrapper.addEventListener('click', (e) => {
            if (e.target === videoWrapper || e.target === video) {
              togglePlayPause();
            }
          });

          // Rewind 10 seconds
          rewindBtn.addEventListener('click', () => {
            video.currentTime = Math.max(0, video.currentTime - 10);
            showControls();
          });

          // Progress bar seeking
          progressContainer.addEventListener('mousedown', (e) => {
            isDragging = true;
            seekToPosition(e);
            showControls();
          });

          progressContainer.addEventListener('mousemove', (e) => {
            if (isDragging) {
              seekToPosition(e);
            } else {
              updateProgressHover(e);
            }
          });

          progressContainer.addEventListener('mouseleave', () => {
            progressHover.style.opacity = '0';
          });

          document.addEventListener('mouseup', () => {
            isDragging = false;
          });

          function seekToPosition(e) {
            const rect = progressContainer.getBoundingClientRect();
            const clickX = e.clientX - rect.left;
            const percent = Math.max(0, Math.min(1, clickX / rect.width));
            video.currentTime = percent * video.duration;
          }

          function updateProgressHover(e) {
            if (!video.duration) return;
            const rect = progressContainer.getBoundingClientRect();
            const hoverX = e.clientX - rect.left;
            const percent = Math.max(0, Math.min(1, hoverX / rect.width));
            const hoverTime = percent * video.duration;
            progressHover.textContent = formatTime(hoverTime);
            progressHover.style.left = (percent * 100) + '%';
            progressHover.style.opacity = '1';
          }

          // Volume control
          volumeBtn.addEventListener('click', () => {
            if (isMuted || currentVolume === 0) {
              video.muted = false;
              video.volume = currentVolume || 0.5;
            } else {
              video.muted = true;
            }
            showControls();
          });

          volumeSlider.addEventListener('click', (e) => {
            const rect = volumeSlider.getBoundingClientRect();
            const clickX = e.clientX - rect.left;
            const volume = Math.max(0, Math.min(1, clickX / rect.width));
            video.volume = volume;
            video.muted = false;
            currentVolume = volume;
            showControls();
          });

          // Settings menu
          settingsBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            settingsMenu.classList.toggle('active');
            showControls();
          });

          document.addEventListener('click', (e) => {
            if (!settingsMenu.contains(e.target)) {
              settingsMenu.classList.remove('active');
            }
          });

          // Playback speed
          speedOptions.querySelectorAll('.speed-option').forEach(option => {
            option.addEventListener('click', (e) => {
              e.stopPropagation();
              const speed = parseFloat(option.dataset.speed);
              video.playbackRate = speed;
              playbackRate = speed;
              currentSpeed.textContent = speed + 'x';
              
              speedOptions.querySelectorAll('.speed-option').forEach(opt => {
                opt.classList.remove('active');
              });
              option.classList.add('active');
              
              settingsMenu.classList.remove('active');
            });
          });

          // Fullscreen
          fullscreenBtn.addEventListener('click', () => {
            if (!document.fullscreenElement) {
              videoWrapper.requestFullscreen().catch(err => {
                console.error('Error entering fullscreen:', err);
              });
            } else {
              document.exitFullscreen();
            }
            showControls();
          });

          document.addEventListener('fullscreenchange', () => {
            isFullscreen = !!document.fullscreenElement;
            fullscreenBtn.textContent = isFullscreen ? '⛶' : '⛶';
          });

          // Mouse movement to show controls
          videoWrapper.addEventListener('mousemove', showControls);
          videoWrapper.addEventListener('mouseleave', hideControls);

          // Touch events for mobile
          videoWrapper.addEventListener('touchstart', showControls);

          // Keyboard shortcuts
          document.addEventListener('keydown', (e) => {
            if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
            
            switch(e.code) {
              case 'Space':
                e.preventDefault();
                togglePlayPause();
                break;
              case 'ArrowLeft':
                e.preventDefault();
                video.currentTime = Math.max(0, video.currentTime - 10);
                showControls();
                break;
              case 'ArrowRight':
                e.preventDefault();
                video.currentTime = Math.min(video.duration, video.currentTime + 10);
                showControls();
                break;
              case 'ArrowUp':
                e.preventDefault();
                video.volume = Math.min(1, video.volume + 0.1);
                showControls();
                break;
              case 'ArrowDown':
                e.preventDefault();
                video.volume = Math.max(0, video.volume - 0.1);
                showControls();
                break;
              case 'KeyM':
                e.preventDefault();
                video.muted = !video.muted;
                showControls();
                break;
              case 'KeyF':
                e.preventDefault();
                if (!document.fullscreenElement) {
                  videoWrapper.requestFullscreen();
                } else {
                  document.exitFullscreen();
                }
                showControls();
                break;
              case 'KeyK':
                e.preventDefault();
                togglePlayPause();
                break;
            }
          });

          // Close button
          if (closeBtn) {
            closeBtn.addEventListener('click', () => {
              sendMessage('close');
            });
          }

          // Retry button
          retryBtn.addEventListener('click', () => {
            errorMessage.style.display = 'none';
            loadingSpinner.style.display = 'block';
            video.load();
          });

          // Send message to React Native
          function sendMessage(type, data = {}) {
            if (window.ReactNativeWebView) {
              window.ReactNativeWebView.postMessage(JSON.stringify({
                type: type,
                ...data
              }));
            }
          }

          // Auto-play if requested
          ${autoPlay ? 'setTimeout(() => video.play(), 500);' : ''}
        })();
      </script>
    </body>
    </html>
  `;

  const handleMessage = (event: any) => {
    try {
      const data = JSON.parse(event.nativeEvent.data);
      
      switch (data.type) {
        case 'loaded':
          // Video metadata loaded
          break;
        case 'play':
          // Video started playing
          break;
        case 'pause':
          // Video paused
          break;
        case 'timeupdate':
          updateProgressTracking(data.currentTime, data.duration);
          break;
        case 'ended':
          updateProgressTracking(data.duration, data.duration);
          onComplete?.();
          break;
        case 'close':
          onClose?.();
          break;
      }
    } catch (error) {
      console.error('Error parsing WebView message:', error);
    }
  };

  return (
    <View style={styles.container}>
      <WebView
        ref={webViewRef}
        source={{ html: htmlContent }}
        style={styles.webview}
        onMessage={handleMessage}
        javaScriptEnabled={true}
        domStorageEnabled={true}
        allowsInlineMediaPlayback={true}
        mediaPlaybackRequiresUserAction={false}
        allowsFullscreenVideo={true}
        mixedContentMode="compatibility"
        startInLoadingState={true}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#000',
  },
  webview: {
    flex: 1,
    backgroundColor: '#000',
  },
});
