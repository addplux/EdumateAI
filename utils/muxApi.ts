/**
 * Mux API Client Utilities
 * Functions to interact with Mux Video API
 * 
 * Note: These functions should be called from your backend, not directly from frontend
 * to protect your API credentials. This file provides TypeScript types and helpers.
 */

/**
 * Mux API Configuration
 * Store these as environment variables in your backend
 */
export interface MuxConfig {
  tokenId: string;
  tokenSecret: string;
  environmentKey?: string; // For test vs production
}

/**
 * Mux Video Asset Response
 */
export interface MuxAsset {
  id: string;
  status: 'preparing' | 'ready' | 'errored';
  duration: number;
  max_stored_resolution: string;
  max_stored_frame_rate: number;
  aspect_ratio: string;
  playback_ids: Array<{
    id: string;
    policy: 'public' | 'signed';
  }>;
  created_at: string;
  passthrough?: string;
}

/**
 * Get Mux playback URL from asset ID
 * This should be called from your backend API
 * 
 * @example
 * // In your backend (Python/Node.js):
 * const asset = await getMuxAsset(assetId, config);
 * const playbackId = asset.playback_ids[0].id;
 * return getMuxPlaybackUrl(playbackId);
 */
export function getMuxPlaybackUrlFromAsset(asset: MuxAsset): string | null {
  if (asset.status !== 'ready' || !asset.playback_ids || asset.playback_ids.length === 0) {
    return null;
  }
  
  const playbackId = asset.playback_ids[0].id;
  return `https://stream.mux.com/${playbackId}.m3u8`;
}

/**
 * Backend API endpoint example for fetching Mux video
 * 
 * Call this from your frontend to get Mux video URLs from your backend:
 * 
 * @example
 * // Frontend code:
 * const response = await fetch('/api/mux/video/YOUR_ASSET_ID');
 * const data = await response.json();
 * // Returns: { hlsUrl: string, playbackId: string, thumbnailUrl: string }
 */
export interface MuxVideoResponse {
  hlsUrl: string;
  playbackId: string;
  thumbnailUrl: string;
  duration?: number;
  status: 'ready' | 'preparing' | 'errored';
}

/**
 * Example backend implementation (Python/FastAPI):
 * 
 * ```python
 * import requests
 * from fastapi import APIRouter, HTTPException
 * 
 * router = APIRouter()
 * 
 * @router.get("/api/mux/video/{asset_id}")
 * async def get_mux_video(asset_id: str):
 *     # Your Mux credentials from environment variables
 *     MUX_TOKEN_ID = os.getenv("MUX_TOKEN_ID")
 *     MUX_TOKEN_SECRET = os.getenv("MUX_TOKEN_SECRET")
 *     
 *     # Get asset from Mux API
 *     response = requests.get(
 *         f"https://api.mux.com/video/v1/assets/{asset_id}",
 *         auth=(MUX_TOKEN_ID, MUX_TOKEN_SECRET)
 *     )
 *     
 *     if response.status_code != 200:
 *         raise HTTPException(status_code=404, detail="Video not found")
 *     
 *     asset = response.json()['data']
 *     
 *     if asset['status'] != 'ready':
 *         raise HTTPException(status_code=202, detail="Video still processing")
 *     
 *     playback_id = asset['playback_ids'][0]['id']
 *     
 *     return {
 *         "hlsUrl": f"https://stream.mux.com/{playback_id}.m3u8",
 *         "playbackId": playback_id,
 *         "thumbnailUrl": f"https://image.mux.com/{playback_id}/thumbnail.png",
 *         "duration": asset.get('duration'),
 *         "status": asset['status']
 *     }
 * ```
 */

