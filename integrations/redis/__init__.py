"""
Redis integration for TechContent Hub.

This module provides Redis functionality for:
- Caching frequently accessed data
- Session storage
- Celery broker and result backend
- Rate limiting and throttling

Redis is configured through Django settings and used
throughout the application for performance optimization.
"""

import redis
from django.conf import settings
from django.core.cache import cache

def get_redis_connection():
    """Get a direct Redis connection for advanced operations."""
    return redis.Redis.from_url(settings.CACHES['default']['LOCATION'])

def clear_cache_pattern(pattern):
    """Clear cache keys matching a pattern."""
    try:
        redis_conn = get_redis_connection()
        keys = redis_conn.keys(pattern)
        if keys:
            redis_conn.delete(*keys)
        return len(keys)
    except Exception:
        return 0

__all__ = [
    'get_redis_connection',
    'clear_cache_pattern',
]
