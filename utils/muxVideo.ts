/**
 * Mux Video API Utilities
 * Helper functions to work with Mux Video API
 */

const MUX_API_BASE_URL = 'https://api.mux.com/video/v1';

/**
 * Get Mux playback URL from playback ID
 * @param playbackId - Mux playback ID
 * @returns HLS playback URL
 */
export function getMuxPlaybackUrl(playbackId: string): string {
  // Mux HLS playback URL format
  return `https://stream.mux.com/${playbackId}.m3u8`;
}

/**
 * Get Mux thumbnail URL from playback ID
 * @param playbackId - Mux playback ID
 * @returns Thumbnail URL
 */
export function getMuxThumbnailUrl(playbackId: string, time?: number): string {
  const timeParam = time ? `?time=${time}` : '';
  return `https://image.mux.com/${playbackId}/thumbnail.png${timeParam}`;
}

/**
 * Check if a URL is a Mux video URL
 * @param url - Video URL to check
 * @returns true if URL is from Mux
 */
export function isMuxVideo(url: string): boolean {
  return url.includes('mux.com') || url.includes('.m3u8');
}

/**
 * Extract playback ID from Mux URL
 * @param url - Mux video URL
 * @returns Playback ID or null
 */
export function extractMuxPlaybackId(url: string): string | null {
  // Extract playback ID from various Mux URL formats
  // https://stream.mux.com/{PLAYBACK_ID}.m3u8
  // https://mux.com/videos/{VIDEO_ID}
  
  const streamMatch = url.match(/stream\.mux\.com\/([^/.]+)/);
  if (streamMatch) {
    return streamMatch[1];
  }
  
  const videoMatch = url.match(/mux\.com\/videos\/([^/]+)/);
  if (videoMatch) {
    return videoMatch[1];
  }
  
  // If URL is already a playback ID
  if (/^[a-zA-Z0-9_-]+$/.test(url) && !url.includes('.')) {
    return url;
  }
  
  return null;
}

/**
 * Convert Mux video ID or URL to HLS playback URL
 * @param muxIdOrUrl - Mux video ID or URL
 * @returns HLS playback URL
 */
export function getMuxHlsUrl(muxIdOrUrl: string): string {
  const playbackId = extractMuxPlaybackId(muxIdOrUrl);
  if (!playbackId) {
    // Assume it's already a valid URL
    return muxIdOrUrl;
  }
  return getMuxPlaybackUrl(playbackId);
}

