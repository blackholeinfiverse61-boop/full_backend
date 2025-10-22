"""
Cache Manager for Integrated Assistant
Simplified version based on the secure embeddings implementation
"""

import logging
import time
from functools import wraps
from typing import Any, Callable, Optional

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CacheManager:
    """Simple in-memory cache manager."""
    
    def __init__(self):
        self.cache = {}
        self.access_times = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache if it exists and hasn't expired."""
        if key in self.cache:
            value, expiry = self.cache[key]
            if time.time() < expiry:
                self.access_times[key] = time.time()
                return value
            else:
                # Expired, remove from cache
                del self.cache[key]
                if key in self.access_times:
                    del self.access_times[key]
        return None
    
    def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        """Set value in cache with TTL (time to live) in seconds."""
        expiry = time.time() + ttl
        self.cache[key] = (value, expiry)
        self.access_times[key] = time.time()
    
    def clear_expired(self) -> None:
        """Remove expired entries from cache."""
        current_time = time.time()
        expired_keys = [
            key for key, (_, expiry) in self.cache.items() 
            if current_time >= expiry
        ]
        for key in expired_keys:
            del self.cache[key]
            if key in self.access_times:
                del self.access_times[key]

# Global cache manager instance
cache_manager = CacheManager()

def cached(ttl: int = 3600):
    """Decorator to cache function results."""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Create cache key from function name and arguments
            key = f"{func.__name__}:{hash(str(args) + str(sorted(kwargs.items())))}"
            
            # Try to get from cache
            result = cache_manager.get(key)
            if result is not None:
                return result
            
            # Call function and cache result
            result = func(*args, **kwargs)
            cache_manager.set(key, result, ttl)
            return result
        return wrapper
    return decorator