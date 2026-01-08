/**
 * API utility functions for making HTTP requests
 * 
 * NOTE: This file is kept for backward compatibility.
 * New code should use app/utils/api.ts which has better SDK 54 support.
 * This file now re-exports from app/utils/api.ts to ensure consistency.
 */

import { apiFetch as appApiFetch, BASE_URL } from '../app/utils/api';

// Re-export from the main API utility for consistency
export { BASE_URL };
export const apiFetch = appApiFetch;

// Keep the ApiResponse interface for backward compatibility
export interface ApiResponse<T = any> {
  data?: T;
  error?: string;
  status?: number;
}

// Re-export helper functions for convenience
export async function apiGet<T = any>(endpoint: string): Promise<T> {
  return appApiFetch<T>(endpoint, { method: 'GET' });
}

export async function apiPost<T = any>(endpoint: string, data?: any): Promise<T> {
  return appApiFetch<T>(endpoint, {
    method: 'POST',
    body: data ? JSON.stringify(data) : undefined,
  });
}

export async function apiPut<T = any>(endpoint: string, data?: any): Promise<T> {
  return appApiFetch<T>(endpoint, {
    method: 'PUT',
    body: data ? JSON.stringify(data) : undefined,
  });
}

export async function apiDelete<T = any>(endpoint: string): Promise<T> {
  return appApiFetch<T>(endpoint, { method: 'DELETE' });
}
