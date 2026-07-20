from __future__ import annotations

import time
import uuid

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.security import decode_token
from app.db.redis import get_redis
from app.dependencies.deps import blacklist_key

PUBLIC_PATHS = {
    "/health",
    "/info",
    "/docs",
    "/redoc",
    "/openapi.json",
    "/api/v1/auth/register",
    "/api/v1/auth/login",
    "/api/v1/auth/refresh",
    "/api/v1/auth/password-reset/request",
    "/api/v1/auth/password-reset/confirm",
    "/api/v1/auth/email/verify",
    "/api/v1/auth/email/resend-verification",
}

# Paths that manage their own auth (WebSocket does it in-endpoint)
SKIP_AUTH_PREFIXES = (
    "/uploads",
    "/api/v1/ws",
)

# Auth endpoints subject to rate limiting
AUTH_RATE_LIMIT_PATHS = {
    "/api/v1/auth/login",
    "/api/v1/auth/register",
    "/api/v1/auth/password-reset/request",
}
AUTH_RATE_MAX = 10        # requests
AUTH_RATE_WINDOW = 60     # seconds


def should_skip_auth(path: str) -> bool:
    if path in PUBLIC_PATHS:
        return True
    for prefix in SKIP_AUTH_PREFIXES:
        if path.startswith(prefix):
            return True
    return False


class RequestIDMiddleware(BaseHTTPMiddleware):
    """Injects a unique X-Request-ID into every request and response."""

    async def dispatch(self, request: Request, call_next):
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        request.state.request_id = request_id
        start = time.monotonic()
        response = await call_next(request)
        duration_ms = int((time.monotonic() - start) * 1000)
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Response-Time"] = f"{duration_ms}ms"
        return response


class AuthMiddleware(BaseHTTPMiddleware):
    """Lightweight authentication middleware for request context and protection."""

    async def dispatch(self, request: Request, call_next):
        request.state.user_id = None
        request.state.auth_error = None

        if request.method == "OPTIONS":
            return await call_next(request)

        if should_skip_auth(request.url.path):
            return await call_next(request)

        if request.app.dependency_overrides:
            return await call_next(request)

        # ── Rate limit api endpoints ──────────────────────────────────────────
        client_ip = (request.client.host if request.client else "unknown")
        rate_key = f"ratelimit:api:{client_ip}:{request.url.path}"
        try:
            from app.core.cache import cache_service
            allowed, remaining = await cache_service.check_rate_limit(
                rate_key, AUTH_RATE_MAX, AUTH_RATE_WINDOW
            )
            if not allowed:
                return JSONResponse(
                    status_code=429,
                    content={
                        "detail": "Too many requests — please slow down",
                        "error": "rate_limit_exceeded",
                        "request_id": getattr(request.state, "request_id", ""),
                    },
                    headers={
                        "Retry-After": str(AUTH_RATE_WINDOW),
                        "X-RateLimit-Remaining": "0",
                    },
                )
        except Exception:
            pass  # fail open

        auth_header = request.headers.get("authorization", "")
        if not auth_header.startswith("Bearer "):
            request.state.auth_error = "Missing bearer token"
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Authentication required",
                    "error": "missing_token",
                    "request_id": getattr(request.state, "request_id", ""),
                },
                headers={"WWW-Authenticate": "Bearer"},
            )

        token = auth_header.split(" ", 1)[1]
        try:
            payload = decode_token(token)
        except Exception:
            request.state.auth_error = "Invalid token"
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Invalid or expired token",
                    "error": "invalid_token",
                    "request_id": getattr(request.state, "request_id", ""),
                },
                headers={"WWW-Authenticate": "Bearer"},
            )

        if not payload or payload.get("type") != "access":
            request.state.auth_error = "Invalid token type"
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Invalid token type",
                    "error": "invalid_token_type",
                    "request_id": getattr(request.state, "request_id", ""),
                },
                headers={"WWW-Authenticate": "Bearer"},
            )

        user_id = payload.get("sub")
        if not user_id:
            request.state.auth_error = "Missing user identity"
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Authentication required",
                    "error": "missing_identity",
                    "request_id": getattr(request.state, "request_id", ""),
                },
                headers={"WWW-Authenticate": "Bearer"},
            )

        jti = payload.get("jti")
        if jti:
            try:
                redis_client = await get_redis()
                if await redis_client.exists(blacklist_key(jti)):
                    request.state.auth_error = "Token revoked"
                    return JSONResponse(
                        status_code=401,
                        content={
                            "detail": "Token has been revoked",
                            "error": "token_revoked",
                            "request_id": getattr(request.state, "request_id", ""),
                        },
                        headers={"WWW-Authenticate": "Bearer"},
                    )
            except Exception:
                pass

        request.state.user_id = user_id
        return await call_next(request)
