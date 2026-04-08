import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Equivalente a RateLimitFilter.java.
    Aplica un límite de 20 peticiones por minuto por IP.
    """

    def __init__(self, app, max_requests: int = 20, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.buckets = {}

    async def dispatch(self, request: Request, call_next):
        if request.method == "OPTIONS":
            return await call_next(request)

        client_ip = request.client.host
        now = time.time()

        # Crear el bucket para la IP si no existe
        if client_ip not in self.buckets:
            self.buckets[client_ip] = {"tokens": self.max_requests, "last_refill": now}

        bucket = self.buckets[client_ip]

        # Lógica de recarga (Refill): Se resetea cada 60 segundos
        time_passed = now - bucket["last_refill"]
        if time_passed >= self.window_seconds:
            bucket["tokens"] = self.max_requests
            bucket["last_refill"] = now

        # Consumo del token
        if bucket["tokens"] > 0:
            bucket["tokens"] -= 1
            response = await call_next(request)
            response.headers["X-RateLimit-Remaining"] = str(bucket["tokens"])
            return response
        else:
            # Límite superado (429)
            return JSONResponse(
                status_code=429,
                content={
                    "code": 429,
                    "message": "Has superado el límite de 20 requests por minuto",
                    "retryAfter": int(self.window_seconds - time_passed),
                },
            )
