import os
import redis.asyncio as redis

# Production-grade Redis scaling
# For local dev: redis://localhost:6379/0
# For Docker: redis://redis:6379/0
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Single shared client with connection pool
redis_client = redis.from_url(
    REDIS_URL,
    encoding="utf-8",
    decode_responses=True,
    max_connections=50
)
