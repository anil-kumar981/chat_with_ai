from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request, HTTPException
from app.core.redis import redis_client
import time


class RateLimitMiddleware(BaseHTTPMiddleware):
    RATE_LIMIT = 10
    WINDOW = 60

    async def dispatch(self, request: Request, call_next):
        ip = request.headers.get("X-Forwarded-For")
        if not ip:
            ip = request.client.host if request.client else "unknown"

        key = f"rate_limit:{ip}"
        now = time.time()

        try:
            pipe = redis_client.pipeline()
            # remove old requests
            pipe.zremrangebyscore(key, 0, now - self.WINDOW)
            # add current request
            pipe.zadd(key, {str(now): now})
            # count the number of requests
            pipe.zcard(key)
            # set expiry(delete key after 60s)
            pipe.expire(key, self.WINDOW)

            # execute pipeline(run redis commands)
            results = await pipe.execute()
            request_count = results[2]

            if request_count > self.RATE_LIMIT:
                raise HTTPException(status_code=429, detail="Too many requests")
        except Exception as e:
            # Handle Redis connection issues or other errors gracefully
            print(f"Middleware Error: {e}")
            # If Redis is down, we might want to fail open or fail closed.
            # Here we choose to fail open (allow the request) but log the error.
            # Alternatively, raise HTTPException(status_code=503, detail="Service Unavailable")

        return await call_next(request)
