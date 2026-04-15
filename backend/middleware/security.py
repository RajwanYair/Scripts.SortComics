"""
Rate limiting and security middleware for the Comic Sorter API.
Provides protection against abuse and unauthorized access.
"""

import time
import hashlib
import os
from collections import defaultdict
from functools import wraps
from typing import Callable, Dict, Optional, Tuple
from fastapi import Request, Response, HTTPException, Depends
from fastapi.security import APIKeyHeader
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Simple in-memory rate limiter using sliding window algorithm.
    For production, consider using Redis-based rate limiting.
    """
    
    def __init__(
        self,
        requests_per_minute: int = 60,
        requests_per_hour: int = 1000,
        burst_limit: int = 10
    ):
        self.requests_per_minute = requests_per_minute
        self.requests_per_hour = requests_per_hour
        self.burst_limit = burst_limit
        self.minute_requests: Dict[str, list] = defaultdict(list)
        self.hour_requests: Dict[str, list] = defaultdict(list)
        self.burst_requests: Dict[str, list] = defaultdict(list)
    
    def _cleanup_old_requests(self, requests: list, window_seconds: int) -> list:
        """Remove requests older than the window."""
        now = time.time()
        return [r for r in requests if now - r < window_seconds]
    
    def is_allowed(self, client_id: str) -> Tuple[bool, Optional[str], Optional[int]]:
        """
        Check if a request from client_id is allowed.
        Returns: (allowed, error_message, retry_after_seconds)
        """
        now = time.time()
        
        # Clean up old requests
        self.minute_requests[client_id] = self._cleanup_old_requests(
            self.minute_requests[client_id], 60
        )
        self.hour_requests[client_id] = self._cleanup_old_requests(
            self.hour_requests[client_id], 3600
        )
        self.burst_requests[client_id] = self._cleanup_old_requests(
            self.burst_requests[client_id], 1
        )
        
        # Check burst limit (10 requests per second)
        if len(self.burst_requests[client_id]) >= self.burst_limit:
            return False, "Too many requests. Slow down.", 1
        
        # Check minute limit
        if len(self.minute_requests[client_id]) >= self.requests_per_minute:
            oldest = min(self.minute_requests[client_id])
            retry_after = int(60 - (now - oldest)) + 1
            return False, f"Rate limit exceeded. Try again in {retry_after} seconds.", retry_after
        
        # Check hour limit
        if len(self.hour_requests[client_id]) >= self.requests_per_hour:
            oldest = min(self.hour_requests[client_id])
            retry_after = int(3600 - (now - oldest)) + 1
            return False, f"Hourly rate limit exceeded. Try again in {retry_after} seconds.", retry_after
        
        # Request allowed, record it
        self.minute_requests[client_id].append(now)
        self.hour_requests[client_id].append(now)
        self.burst_requests[client_id].append(now)
        
        return True, None, None
    
    def get_remaining(self, client_id: str) -> Dict[str, int]:
        """Get remaining requests for each limit."""
        self.minute_requests[client_id] = self._cleanup_old_requests(
            self.minute_requests[client_id], 60
        )
        self.hour_requests[client_id] = self._cleanup_old_requests(
            self.hour_requests[client_id], 3600
        )
        
        return {
            "minute": max(0, self.requests_per_minute - len(self.minute_requests[client_id])),
            "hour": max(0, self.requests_per_hour - len(self.hour_requests[client_id])),
        }


# Global rate limiter instance
rate_limiter = RateLimiter()


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware to apply rate limiting to all requests."""
    
    def __init__(self, app, limiter: RateLimiter = None, exclude_paths: list = None):
        super().__init__(app)
        self.limiter = limiter or rate_limiter
        self.exclude_paths = exclude_paths or ["/health", "/docs", "/openapi.json", "/redoc"]
    
    def _get_client_id(self, request: Request) -> str:
        """Get a unique client identifier from the request."""
        # Use X-Forwarded-For for proxied requests, fallback to client host
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            client_ip = forwarded_for.split(",")[0].strip()
        else:
            client_ip = request.client.host if request.client else "unknown"
        
        # Include API key if present for more granular limiting
        api_key = request.headers.get("X-API-Key", "")
        
        return hashlib.md5(f"{client_ip}:{api_key}".encode()).hexdigest()
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        # Skip rate limiting for excluded paths
        if any(request.url.path.startswith(path) for path in self.exclude_paths):
            return await call_next(request)
        
        client_id = self._get_client_id(request)
        allowed, error_msg, retry_after = self.limiter.is_allowed(client_id)
        
        if not allowed:
            logger.warning(f"Rate limit exceeded for client {client_id}: {error_msg}")
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Too Many Requests",
                    "message": error_msg,
                    "retry_after": retry_after
                },
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Remaining": "0"
                }
            )
        
        response = await call_next(request)
        
        # Add rate limit headers
        remaining = self.limiter.get_remaining(client_id)
        response.headers["X-RateLimit-Limit-Minute"] = str(self.limiter.requests_per_minute)
        response.headers["X-RateLimit-Remaining-Minute"] = str(remaining["minute"])
        response.headers["X-RateLimit-Limit-Hour"] = str(self.limiter.requests_per_hour)
        response.headers["X-RateLimit-Remaining-Hour"] = str(remaining["hour"])
        
        return response


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        response = await call_next(request)
        
        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        
        # Content Security Policy (adjust as needed)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "connect-src 'self' ws: wss:;"
        )
        
        return response


# API Key Authentication (Optional)
API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)

# Load valid API keys from environment or config
def get_valid_api_keys() -> set:
    """Load valid API keys from environment."""
    keys_str = os.environ.get("COMIC_SORTER_API_KEYS", "")
    if keys_str:
        return set(k.strip() for k in keys_str.split(",") if k.strip())
    return set()


async def verify_api_key(api_key: Optional[str] = Depends(API_KEY_HEADER)) -> Optional[str]:
    """
    Verify the API key if authentication is enabled.
    Returns the API key if valid, None if auth is disabled, raises HTTPException if invalid.
    """
    valid_keys = get_valid_api_keys()
    
    # If no API keys configured, authentication is disabled
    if not valid_keys:
        return None
    
    # API key required but not provided
    if not api_key:
        raise HTTPException(
            status_code=401,
            detail="API key required. Provide X-API-Key header.",
            headers={"WWW-Authenticate": "ApiKey"}
        )
    
    # Verify the key
    if api_key not in valid_keys:
        logger.warning(f"Invalid API key attempt: {api_key[:8]}...")
        raise HTTPException(
            status_code=403,
            detail="Invalid API key.",
        )
    
    return api_key


def require_api_key(func: Callable) -> Callable:
    """Decorator to require API key for specific endpoints."""
    @wraps(func)
    async def wrapper(*args, api_key: str = Depends(verify_api_key), **kwargs):
        return await func(*args, **kwargs)
    return wrapper


class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log all incoming requests for debugging and monitoring."""
    
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Log the request
        logger.info(
            f"{request.method} {request.url.path} - "
            f"Status: {response.status_code} - "
            f"Duration: {duration:.3f}s - "
            f"Client: {request.client.host if request.client else 'unknown'}"
        )
        
        # Add timing header
        response.headers["X-Response-Time"] = f"{duration:.3f}s"
        
        return response


def setup_security(app, enable_rate_limiting: bool = True, enable_security_headers: bool = True):
    """
    Setup security middleware for the FastAPI application.
    
    Args:
        app: FastAPI application instance
        enable_rate_limiting: Enable rate limiting middleware
        enable_security_headers: Enable security headers middleware
    """
    # Add middlewares in reverse order (last added = first executed)
    if enable_security_headers:
        app.add_middleware(SecurityHeadersMiddleware)
        logger.info("Security headers middleware enabled")
    
    if enable_rate_limiting:
        app.add_middleware(RateLimitMiddleware)
        logger.info("Rate limiting middleware enabled")
    
    app.add_middleware(RequestLoggingMiddleware)
    logger.info("Request logging middleware enabled")
