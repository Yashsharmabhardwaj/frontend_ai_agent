import os
import time
import json
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

RATE_LIMIT_WINDOW = 3600  # 1 hour in seconds
RATE_LIMIT_MAX = 100  # max requests per window
REFERENCE_CACHE_TTL = 86400  # 24 hours

# Local cache directory
CACHE_DIR = Path(os.environ.get("LOCAL_STORAGE_DIR", "/app/data")) / "cache"


class RedisStorage:
    """Local file-based rate limiting and reference caching.

    Uses the filesystem instead of Redis for simplicity.
    """

    def __init__(self):
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        (CACHE_DIR / "rate_limits").mkdir(exist_ok=True)
        (CACHE_DIR / "references").mkdir(exist_ok=True)
        logger.info(f"Using local cache storage at: {CACHE_DIR}")

    async def check_rate_limit(self, client_ip: str) -> bool:
        """Check if the client IP is within rate limits.

        Args:
            client_ip: Client IP address.

        Returns:
            True if request is allowed, False if rate limited.
        """
        try:
            safe_ip = client_ip.replace(".", "_").replace(":", "_")
            limit_file = CACHE_DIR / "rate_limits" / f"{safe_ip}.json"

            now = time.time()

            if limit_file.exists():
                data = json.loads(limit_file.read_text())
                window_start = data.get("window_start", 0)
                count = data.get("count", 0)

                # Reset window if expired
                if now - window_start > RATE_LIMIT_WINDOW:
                    data = {"window_start": now, "count": 1}
                    limit_file.write_text(json.dumps(data))
                    return True

                if count >= RATE_LIMIT_MAX:
                    return False

                data["count"] = count + 1
                limit_file.write_text(json.dumps(data))
                return True
            else:
                data = {"window_start": now, "count": 1}
                limit_file.write_text(json.dumps(data))
                return True

        except Exception as e:
            logger.warning(f"Rate limit check failed: {e}")
            return True  # Fail open

    async def get_remaining_requests(self, client_ip: str) -> int:
        """Get remaining requests for the client IP."""
        try:
            safe_ip = client_ip.replace(".", "_").replace(":", "_")
            limit_file = CACHE_DIR / "rate_limits" / f"{safe_ip}.json"

            if not limit_file.exists():
                return RATE_LIMIT_MAX

            data = json.loads(limit_file.read_text())
            now = time.time()

            if now - data.get("window_start", 0) > RATE_LIMIT_WINDOW:
                return RATE_LIMIT_MAX

            return max(0, RATE_LIMIT_MAX - data.get("count", 0))
        except Exception:
            return RATE_LIMIT_MAX

    async def cache_reference(self, url: str, data: dict) -> None:
        """Cache scraped reference data with TTL."""
        try:
            # Use a hash of the URL as filename
            import hashlib
            url_hash = hashlib.md5(url.encode()).hexdigest()
            cache_file = CACHE_DIR / "references" / f"{url_hash}.json"

            cache_data = {
                "url": url,
                "data": data,
                "cached_at": time.time(),
                "ttl": REFERENCE_CACHE_TTL,
            }
            cache_file.write_text(json.dumps(cache_data))
        except Exception as e:
            logger.warning(f"Failed to cache reference for {url}: {e}")

    async def get_cached_reference(self, url: str) -> Optional[dict]:
        """Retrieve cached reference data."""
        try:
            import hashlib
            url_hash = hashlib.md5(url.encode()).hexdigest()
            cache_file = CACHE_DIR / "references" / f"{url_hash}.json"

            if not cache_file.exists():
                return None

            cache_data = json.loads(cache_file.read_text())

            # Check TTL
            cached_at = cache_data.get("cached_at", 0)
            ttl = cache_data.get("ttl", REFERENCE_CACHE_TTL)
            if time.time() - cached_at > ttl:
                cache_file.unlink(missing_ok=True)
                return None

            return cache_data.get("data")
        except Exception as e:
            logger.warning(f"Failed to get cached reference for {url}: {e}")
            return None

    async def close(self):
        """No-op for file-based storage."""
        pass
