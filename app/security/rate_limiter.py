from collections import defaultdict, deque
from time import time

from fastapi import HTTPException, Request, status

from app.config import settings


request_history: dict[str, deque[float]] = defaultdict(deque)


def get_client_id(request: Request) -> str:
    """Return the best available client identifier for rate limiting."""
    # In local development, request.client.host is enough.
    # In production behind a trusted proxy, X-Forwarded-For can identify the
    # original browser IP, but only enable this when your host sets it safely.
    forwarded_for = request.headers.get("x-forwarded-for")

    if settings.trust_proxy_headers and forwarded_for:
        return forwarded_for.split(",")[0].strip()

    if request.client and request.client.host:
        return request.client.host

    return "unknown-client"


def remove_expired_requests(request_times: deque[float], now: float) -> None:
    """Remove request timestamps that are outside the rate limit window."""
    # We keep only recent requests in memory. This makes the limiter small and
    # fast for a single-process demo deployment.
    oldest_allowed_time = now - settings.rate_limit_window_seconds

    while request_times and request_times[0] < oldest_allowed_time:
        request_times.popleft()


def check_rate_limit(request: Request) -> None:
    """Raise an HTTP 429 error when a client sends too many /ask requests."""
    # This protects the expensive path. Once OpenAI is enabled, every /ask call
    # may cost money, so we limit repeated requests from the same client.
    if not settings.rate_limit_enabled:
        return

    now = time()
    client_id = get_client_id(request)
    request_times = request_history[client_id]

    remove_expired_requests(request_times, now)

    if len(request_times) >= settings.rate_limit_max_requests:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=(
                "Too many requests. Please wait before asking another question."
            ),
        )

    request_times.append(now)
