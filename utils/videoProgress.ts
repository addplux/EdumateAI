/**
 * Video Progress Tracking Utility
 * Tracks video watching progress and updates course progress
 */

import { apiFetch } from '../app/utils/api';

export interface VideoProgress {
  video_id: string;
  watched_percentage: number;
  completed: boolean;
  current_time?: number;
  total_duration?: number;
  last_watched?: string;
  watch_count?: number;
}

export interface CourseProgress {
  progress_percentage: number;
  videos_watched: number;
  total_videos: number;
  completed_videos: number;
}

export class VideoProgressTracker {
  private static instance: VideoProgressTracker;
  private progressCallbacks: Map<string, (progress: number) => void> = new Map();
  private updateInterval: ReturnType<typeof setInterval> | null = null;
  private currentVideo: {
    videoId: string;
    courseId: string;
    userId: string;
    startTime: number;
    totalDuration: number;
  } | null = null;

  static getInstance(): VideoProgressTracker {
    if (!VideoProgressTracker.instance) {
      VideoProgressTracker.instance = new VideoProgressTracker();
    }
    return VideoProgressTracker.instance;
  }

  /**
   * Start tracking a video
   */
  async startTracking(
    videoId: string,
    courseId: string,
    userId: string = 'anonymous',
    totalDuration: number = 0
  ): Promise<void> {
    try {
      // Stop any existing tracking
      this.stopTracking();

      // Start new tracking
      this.currentVideo = {
        videoId,
        courseId,
        userId,
        startTime: Date.now(),
        totalDuration
      };

      // Initialize progress on backend
      // Initialize progress on backend
      // Backend expects query parameters for this endpoint
      const queryParams = new URLSearchParams({
        video_id: videoId,
        course_id: courseId,
        course_title: '',
        video_title: ''
      }).toString();

      await apiFetch(`/api/v1/video-progress/track/start?${queryParams}`, {
        method: 'POST'
      });

      // Start periodic updates
      this.startPeriodicUpdates();
    } catch (error) {
      console.error('Error starting video tracking:', error);
      // Don't throw - tracking should not break video playback
    }
  }

  /**
   * Stop tracking current video
   */
  stopTracking(): void {
    if (this.updateInterval) {
      clearInterval(this.updateInterval);
      this.updateInterval = null;
    }
    this.currentVideo = null;
  }

  /**
   * Update video progress
   */
  async updateProgress(
    currentTime: number,
    totalDuration: number,
    videoId?: string,
    courseId?: string,
    userId?: string
  ): Promise<VideoProgress | null> {
    try {
      const video = videoId ? { videoId, courseId: courseId || '', userId: userId || 'anonymous' } : this.currentVideo;

      if (!video) {
        console.warn('No video being tracked');
        return null;
      }

      // Validate duration to prevent NaN
      if (totalDuration <= 0) {
        console.warn('Invalid duration, skipping progress update');
        return null;
      }

      const watchedPercentage = (currentTime / totalDuration) * 100;

      const response = await apiFetch<VideoProgress>('/api/v1/video-progress/track/progress', {
        method: 'POST',
        body: JSON.stringify({
          video_id: video.videoId,
          course_id: video.courseId,
          current_time: currentTime,
          duration: totalDuration,
          is_paused: false
        })
      });

      // Notify callbacks
      this.progressCallbacks.forEach(callback => {
        callback(watchedPercentage);
      });

      return response;
    } catch (error) {
      console.error('Error updating video progress:', error);
      // Don't throw - progress tracking should not break video playback
      return null;
    }
  }

  /**
   * Get current video progress
   */
  async getVideoProgress(
    videoId: string,
    courseId: string,
    userId: string = 'anonymous'
  ): Promise<VideoProgress | null> {
    try {
      const response = await apiFetch<VideoProgress>(
        `/api/v1/video-progress/progress?video_id=${videoId}&course_id=${courseId}`
      );
      return response;
    } catch (error) {
      console.error('Error getting video progress:', error);
      return null;
    }
  }

  /**
   * Get course progress
   */
  async getCourseProgress(
    courseId: string,
    userId: string = 'anonymous'
  ): Promise<CourseProgress | null> {
    try {
      const response = await apiFetch<CourseProgress>(
        `/api/v1/video-progress/analytics/course/${courseId}`
      );
      return response;
    } catch (error) {
      console.error('Error getting course progress:', error);
      return null;
    }
  }

  /**
   * Mark video as completed
   */
  async markVideoCompleted(
    videoId: string,
    courseId: string,
    userId: string = 'anonymous'
  ): Promise<void> {
    try {
      // Mark as completed by updating progress to 100%
      await apiFetch('/api/v1/video-progress/track/progress', {
        method: 'POST',
        body: JSON.stringify({
          video_id: videoId,
          course_id: courseId,
          watched_percentage: 100
        })
      });
    } catch (error) {
      console.error('Error marking video as completed:', error);
      // Don't throw - completion tracking should not break video playback
    }
  }

  /**
   * Start periodic progress updates
   */
  private startPeriodicUpdates(): void {
    this.updateInterval = setInterval(() => {
      if (this.currentVideo) {
        // Simulate progress update (in real app, this would come from video player)
        const elapsed = Date.now() - this.currentVideo.startTime;
        const progress = this.currentVideo.totalDuration > 0
          ? (elapsed / (this.currentVideo.totalDuration * 1000)) * 100
          : 0;

        if (progress > 0 && progress <= 100) {
          this.updateProgress(
            elapsed / 1000,
            this.currentVideo.totalDuration,
            this.currentVideo.videoId,
            this.currentVideo.courseId,
            this.currentVideo.userId
          );
        }
      }
    }, 5000); // Update every 5 seconds
  }

  /**
   * Add progress callback
   */
  addProgressCallback(id: string, callback: (progress: number) => void): void {
    this.progressCallbacks.set(id, callback);
  }

  /**
   * Remove progress callback
   */
  removeProgressCallback(id: string): void {
    this.progressCallbacks.delete(id);
  }

  /**
   * Get current tracking info
   */
  getCurrentTracking(): typeof this.currentVideo {
    return this.currentVideo;
  }
}

// Export singleton instance
export const videoProgressTracker = VideoProgressTracker.getInstance();
