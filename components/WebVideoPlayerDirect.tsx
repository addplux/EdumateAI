/**
 * Direct HTML5 Web Video Player (for web browser)
 * Uses native HTML5 video element instead of WebView
 * Udemy-style controls and interface
 */

import React, { useEffect, useRef, useState } from 'react';
import { View, StyleSheet } from 'react-native';

interface WebVideoPlayerDirectProps {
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

export default function WebVideoPlayerDirect({
  videoUrl,
  videoId,
  courseId,
  title = 'Video Player',
  onClose,
  autoPlay = false,
  startTime = 0,
  onComplete
}: WebVideoPlayerDirectProps) {
  const videoRef = useRef<HTMLVideoElement | null>(null);
  const containerRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    // This component only renders on web
    if (typeof window === 'undefined') return;

    const container = document.getElementById('web-video-container');
    if (!container) return;

    // Create and inject the video player HTML
    container.innerHTML = `
      <style>
        #web-video-container {
          position: relative;
          width: 100%;
          height: 100vh;
          background: #000;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        #web-video-container video {
          width: 100%;
          height: 100%;
          object-fit: contain;
        }

        .web-video-controls {
          position: absolute;
          bottom: 0;
          left: 0;
          right: 0;
          background: linear-gradient(to top, rgba(0,0,0,0.9), transparent);
          padding: 20px;
          opacity: 0;
          transition: opacity 0.3s;
        }

        #web-video-container:hover .web-video-controls {
          opacity: 1;
        }

        .web-video-progress {
          width: 100%;
          height: 6px;
          background: rgba(255,255,255,0.3);
          border-radius: 3px;
          cursor: pointer;
          margin-bottom: 12px;
          position: relative;
        }

        .web-video-progress:hover {
          height: 8px;
        }

        .web-video-progress-fill {
          height: 100%;
          background: #5624d0;
          border-radius: 3px;
          width: 0%;
          transition: width 0.1s;
        }

        .web-video-buttons {
          display: flex;
          align-items: center;
          gap: 16px;
        }

        .web-video-btn {
          background: transparent;
          border: none;
          color: #fff;
          cursor: pointer;
          font-size: 24px;
          padding: 8px;
          border-radius: 4px;
          transition: background 0.2s;
          display: flex;
          align-items: center;
          justify-content: center;
        }

        .web-video-btn:hover {
          background: rgba(255,255,255,0.1);
        }

        .web-video-time {
          color: #fff;
          font-size: 14px;
          margin-left: auto;
        }

        .web-video-fullscreen {
          margin-left: 12px;
        }
      </style>

      <video 
        id="web-video-element"
        src="${videoUrl}"
        ${autoPlay ? 'autoplay' : ''}
        preload="metadata"
        playsinline
        webkit-playsinline
      >
      </video>

      <div class="web-video-controls">
        <div class="web-video-progress" id="web-video-progress">
          <div class="web-video-progress-fill" id="web-video-progress-fill"></div>
        </div>
        <div class="web-video-buttons">
          <button class="web-video-btn" id="web-video-play-pause">▶</button>
          <button class="web-video-btn" id="web-video-rewind">⏪</button>
          <button class="web-video-btn" id="web-video-volume">🔊</button>
          <div class="web-video-time" id="web-video-time">0:00 / 0:00</div>
          <button class="web-video-btn web-video-fullscreen" id="web-video-fullscreen">⛶</button>
          ${onClose ? '<button class="web-video-btn" id="web-video-close">✕</button>' : ''}
        </div>
      </div>
    `;

    // Get elements
    const video = document.getElementById('web-video-element') as HTMLVideoElement;
    const playPauseBtn = document.getElementById('web-video-play-pause');
    const rewindBtn = document.getElementById('web-video-rewind');
    const volumeBtn = document.getElementById('web-video-volume');
    const fullscreenBtn = document.getElementById('web-video-fullscreen');
    const closeBtn = document.getElementById('web-video-close');
    const progressBar = document.getElementById('web-video-progress');
    const progressFill = document.getElementById('web-video-progress-fill');
    const timeDisplay = document.getElementById('web-video-time');

    if (!video) return;

    // Set start time
    if (startTime > 0) {
      video.currentTime = startTime;
    }

    // Play/Pause
    playPauseBtn?.addEventListener('click', () => {
      if (video.paused) {
        video.play();
        if (playPauseBtn) playPauseBtn.textContent = '⏸';
      } else {
        video.pause();
        if (playPauseBtn) playPauseBtn.textContent = '▶';
      }
    });

    // Rewind
    rewindBtn?.addEventListener('click', () => {
      video.currentTime = Math.max(0, video.currentTime - 10);
    });

    // Volume
    volumeBtn?.addEventListener('click', () => {
      video.muted = !video.muted;
      if (volumeBtn) volumeBtn.textContent = video.muted ? '🔇' : '🔊';
    });

    // Fullscreen
    fullscreenBtn?.addEventListener('click', () => {
      if (!document.fullscreenElement) {
        container.requestFullscreen();
      } else {
        document.exitFullscreen();
      }
    });

    // Close
    closeBtn?.addEventListener('click', () => {
      onClose?.();
    });

    // Progress
    progressBar?.addEventListener('click', (e) => {
      const rect = progressBar.getBoundingClientRect();
      const percent = (e.clientX - rect.left) / rect.width;
      video.currentTime = percent * video.duration;
    });

    // Update progress
    video.addEventListener('timeupdate', () => {
      const percent = (video.currentTime / video.duration) * 100 || 0;
      if (progressFill) progressFill.style.width = percent + '%';
      
      const formatTime = (sec: number) => {
        const mins = Math.floor(sec / 60);
        const secs = Math.floor(sec % 60);
        return `${mins}:${secs.toString().padStart(2, '0')}`;
      };
      
      if (timeDisplay) {
        timeDisplay.textContent = `${formatTime(video.currentTime)} / ${formatTime(video.duration || 0)}`;
      }
    });

    // On ended
    video.addEventListener('ended', () => {
      onComplete?.();
      if (playPauseBtn) playPauseBtn.textContent = '▶';
    });

    return () => {
      container.innerHTML = '';
    };
  }, [videoUrl, autoPlay, startTime, onClose, onComplete]);

  return <div id="web-video-container" style={{ width: '100%', height: '100vh' }} />;
}

const styles = StyleSheet.create({});

