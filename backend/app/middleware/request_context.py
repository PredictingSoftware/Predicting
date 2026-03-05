import time
import uuid
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from app.core.config import get_settings


class RequestContextMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        settings = get_settings()
        if request.method in {'POST', 'PUT', 'PATCH'}:
            cl = request.headers.get('content-length')
            if cl and int(cl) > settings.max_body_bytes:
                return JSONResponse({'detail': 'Request too large'}, status_code=413)

        request_id = str(uuid.uuid4())
        start = time.time()
        response = await call_next(request)
        response.headers['X-Request-ID'] = request_id
        response.headers['X-Process-Time'] = str(round(time.time() - start, 4))
        return response
