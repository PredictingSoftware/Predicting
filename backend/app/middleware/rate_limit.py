import time
from collections import defaultdict, deque
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from app.core.config import get_settings


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.hits = defaultdict(deque)

    async def dispatch(self, request, call_next):
        settings = get_settings()
        if settings.env != 'prod':
            return await call_next(request)

        key = request.client.host if request.client else 'unknown'
        now = time.time()
        q = self.hits[key]
        while q and now - q[0] > 1:
            q.popleft()
        if len(q) >= settings.rate_limit_burst:
            return JSONResponse({'detail': 'Rate limit exceeded'}, status_code=429)
        q.append(now)
        return await call_next(request)
