import time
from typing import Dict, Tuple

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.redis import cache_get, cache_set
from app.core.exceptions import RateLimitError


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware using Redis."""
    
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
    
    async def dispatch(self, request: Request, call_next) -> Response:
        # Skip for health checks
        if request.url.path == "/health":
            return await call_next(request)
        
        # Get client identifier
        client_id = self._get_client_id(request)
        key = f"rate_limit:{client_id}"
        
        # Check rate limit
        current = await cache_get(key) or 0
        
        if current >= self.requests_per_minute:
            raise RateLimitError(
                f"Rate limit exceeded. Max {self.requests_per_minute} requests per minute."
            )
        
        # Increment counter
        await cache_set(key, current + 1, expire=60)
        
        return await call_next(request)
    
    def _get_client_id(self, request: Request) -> str:
        """Get client identifier from request."""
        # Prefer authenticated user
        auth = request.headers.get("authorization", "")
        if auth.startswith("Bearer "):
            # Use token prefix as identifier (don't decode)
            return f"token:{auth[7:15]}"
        
        # Fall back to IP
        forwarded = request.headers.get("x-forwarded-for")
        if forwarded:
            return f"ip:{forwarded.split(',')[0].strip()}"
        
        return f"ip:{request.client.host if request.client else 'unknown'}"
