"""
Caching Service for Recommendations and Other Data
Provides in-memory caching with TTL (Time To Live) support
"""

import logging
import time
from typing import Dict, Any, Optional, Callable
from datetime import datetime, timedelta
from threading import Lock

logger = logging.getLogger(__name__)


class CacheEntry:
    """Represents a single cache entry with expiration"""
    
    def __init__(self, value: Any, ttl_seconds: int = 300):
        self.value = value
        self.created_at = time.time()
        self.ttl_seconds = ttl_seconds
        self.expires_at = self.created_at + ttl_seconds
    
    def is_expired(self) -> bool:
        """Check if cache entry has expired"""
        return time.time() > self.expires_at
    
    def get_remaining_ttl(self) -> float:
        """Get remaining TTL in seconds"""
        remaining = self.expires_at - time.time()
        return max(0, remaining)


class CacheService:
    """
    Simple in-memory cache service with TTL support
    Thread-safe for concurrent access
    """
    
    def __init__(self, default_ttl: int = 300):
        """
        Initialize cache service
        
        Args:
            default_ttl: Default TTL in seconds (default: 5 minutes)
        """
        self._cache: Dict[str, CacheEntry] = {}
        self._lock = Lock()
        self.default_ttl = default_ttl
        logger.info(f"CacheService initialized with default TTL: {default_ttl}s")
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        with self._lock:
            entry = self._cache.get(key)
            
            if entry is None:
                return None
            
            if entry.is_expired():
                # Remove expired entry
                del self._cache[key]
                logger.debug(f"Cache entry expired and removed: {key}")
                return None
            
            return entry.value
    
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        """
        Set value in cache
        
        Args:
            key: Cache key
            value: Value to cache
            ttl_seconds: TTL in seconds (uses default if None)
        """
        ttl = ttl_seconds if ttl_seconds is not None else self.default_ttl
        
        with self._lock:
            self._cache[key] = CacheEntry(value, ttl)
            logger.debug(f"Cache entry set: {key} (TTL: {ttl}s)")
    
    def delete(self, key: str) -> bool:
        """
        Delete cache entry
        
        Args:
            key: Cache key
            
        Returns:
            True if deleted, False if not found
        """
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                logger.debug(f"Cache entry deleted: {key}")
                return True
            return False
    
    def clear(self) -> None:
        """Clear all cache entries"""
        with self._lock:
            count = len(self._cache)
            self._cache.clear()
            logger.info(f"Cache cleared: {count} entries removed")
    
    def get_or_set(self, key: str, factory: Callable[[], Any], ttl_seconds: Optional[int] = None) -> Any:
        """
        Get value from cache, or set it using factory function if not found
        
        Args:
            key: Cache key
            factory: Function to call if cache miss
            ttl_seconds: TTL in seconds (uses default if None)
            
        Returns:
            Cached or newly created value
        """
        value = self.get(key)
        
        if value is None:
            # Cache miss - call factory
            value = factory()
            self.set(key, value, ttl_seconds)
            logger.debug(f"Cache miss - factory called for: {key}")
        else:
            logger.debug(f"Cache hit: {key}")
        
        return value
    
    def invalidate_pattern(self, pattern: str) -> int:
        """
        Invalidate cache entries matching a pattern (simple prefix match)
        
        Args:
            pattern: Prefix pattern to match
            
        Returns:
            Number of entries invalidated
        """
        with self._lock:
            keys_to_delete = [key for key in self._cache.keys() if key.startswith(pattern)]
            for key in keys_to_delete:
                del self._cache[key]
            
            if keys_to_delete:
                logger.info(f"Invalidated {len(keys_to_delete)} cache entries matching pattern: {pattern}")
            
            return len(keys_to_delete)
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics
        
        Returns:
            Dictionary with cache stats
        """
        with self._lock:
            total_entries = len(self._cache)
            expired_entries = sum(1 for entry in self._cache.values() if entry.is_expired())
            active_entries = total_entries - expired_entries
            
            return {
                'total_entries': total_entries,
                'active_entries': active_entries,
                'expired_entries': expired_entries,
                'default_ttl': self.default_ttl,
            }
    
    def cleanup_expired(self) -> int:
        """
        Remove all expired entries
        
        Returns:
            Number of entries removed
        """
        with self._lock:
            expired_keys = [key for key, entry in self._cache.items() if entry.is_expired()]
            for key in expired_keys:
                del self._cache[key]
            
            if expired_keys:
                logger.debug(f"Cleaned up {len(expired_keys)} expired cache entries")
            
            return len(expired_keys)


# Global cache service instance
cache_service = CacheService(default_ttl=300)  # 5 minutes default TTL

# Specialized cache keys
def get_recommendation_cache_key(user_id: str) -> str:
    """Generate cache key for user recommendations"""
    return f"recommendations:user:{user_id}"

def get_dashboard_cache_key(user_id: str) -> str:
    """Generate cache key for user dashboard"""
    return f"dashboard:user:{user_id}"

def invalidate_user_cache(user_id: str) -> int:
    """Invalidate all cache entries for a user"""
    pattern = f"user:{user_id}"
    return cache_service.invalidate_pattern(pattern)

