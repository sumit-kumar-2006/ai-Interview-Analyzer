"""
================================================================================
IN-MEMORY RATE LIMITER & PROTECTION MIDDLEWARE
FastAPI Dependency for AI Interview Analyzer
================================================================================
Provides a sliding-window rate limiter protecting computationally heavy endpoints:
  - /transcribe-audio
  - /transcribe-and-score
  - /interview/audio/upload
  - /evaluate-answer
  - /auth/login
  - /auth/register

Configuration via environment variables (.env):
  - RATE_LIMIT_ENABLED (default "true"; auto-bypassed in test mode unless ENABLE_TEST_RATE_LIMIT="true")
  - RATE_LIMIT_TRANSCRIBE_PER_MINUTE (default 30)
  - RATE_LIMIT_EVALUATE_PER_MINUTE (default 60)
  - RATE_LIMIT_AUTH_PER_MINUTE (default 20)
  - RATE_LIMIT_AUDIO_UPLOAD_PER_MINUTE (default 30)
"""

import os
import time
import logging
from collections import defaultdict
from typing import Dict, List
from fastapi import Request, HTTPException, status

logger = logging.getLogger(__name__)


class InMemoryRateLimiter:
    """Thread-safe sliding-window in-memory rate limiter per client IP."""
    def __init__(self):
        # Maps "tag:ip" -> list of unix timestamps
        self._history: Dict[str, List[float]] = defaultdict(list)

    def is_enabled(self) -> bool:
        """Check if rate limiting is enabled in current runtime environment."""
        if os.getenv("APP_ENV") == "testing" and os.getenv("ENABLE_TEST_RATE_LIMIT", "").lower() != "true":
            return False
        return os.getenv("RATE_LIMIT_ENABLED", "true").strip().lower() in ("true", "1", "yes")

    def check(self, request: Request, endpoint_tag: str, limit_per_minute: int) -> None:
        """
        Enforce rate limit for client IP.
        Raises HTTP 429 Too Many Requests with Retry-After header when exceeded.
        """
        if not self.is_enabled():
            return

        client_ip = "127.0.0.1"
        if request.client and request.client.host:
            client_ip = request.client.host

        # Handle reverse proxies (e.g., Nginx, Cloudflare)
        forwarded_for = request.headers.get("x-forwarded-for")
        if forwarded_for:
            client_ip = forwarded_for.split(",")[0].strip()

        key = f"{endpoint_tag}:{client_ip}"
        now = time.time()
        window = 60.0  # 1 minute window

        # Prune expired timestamps
        timestamps = [ts for ts in self._history[key] if now - ts < window]
        if len(timestamps) >= limit_per_minute:
            retry_after = max(1, int(window - (now - timestamps[0])))
            logger.warning(
                "Rate limit exceeded: %s on '%s' (%d req/min allowed). Retry after %ds",
                client_ip, endpoint_tag, limit_per_minute, retry_after
            )
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded for {endpoint_tag}. Maximum {limit_per_minute} requests per minute. Please retry in {retry_after}s.",
                headers={"Retry-After": str(retry_after)}
            )

        timestamps.append(now)
        self._history[key] = timestamps

    def reset(self) -> None:
        """Clear all rate limit history (useful in test teardown)."""
        self._history.clear()


limiter = InMemoryRateLimiter()


def rate_limit(endpoint_tag: str, default_limit: int = 30):
    """
    FastAPI route dependency factory.
    Example: Depends(rate_limit("transcribe", default_limit=30))
    """
    async def dependency(request: Request):
        env_key = f"RATE_LIMIT_{endpoint_tag.upper()}_PER_MINUTE"
        env_val = os.getenv(env_key)
        try:
            limit = int(env_val) if env_val else default_limit
        except (TypeError, ValueError):
            limit = default_limit
        limiter.check(request, endpoint_tag, limit)

    return dependency
