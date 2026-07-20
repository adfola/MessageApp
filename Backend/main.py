import json
import os
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, Query, Request, WebSocket, WebSocketDisconnect
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.features.users.routes import router as users_router
from app.core.config import settings
from app.core.middleware import AuthMiddleware, RequestIDMiddleware
from app.core.security import decode_token
from app.db.redis import check_redis_connection, close_redis
from app.db.session import check_database_connection, init_db
from app.features.auth.routes import router as auth_router
from app.features.chat.routes import router as chat_router
from app.features.friends.routes import router as friends_router
from app.features.notifications.routes import router as notifications_router
from app.websocket.manager import manager

_START_TIME = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield
    await close_redis()


app = FastAPI(
    title=settings.project_name,
    version="1.0.0",
    description="Secure real-time messaging API",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────────────────
origins = []
if settings.cors_origins:
    if isinstance(settings.cors_origins, str):
        try:
            origins = json.loads(settings.cors_origins)
        except ValueError:
            origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
    elif isinstance(settings.cors_origins, list):
        origins = settings.cors_origins
else:
    origins = ["*"]

if settings.debug:
    origins = ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True if "*" not in origins else False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Middleware ─────────────────────────────────────────────────────────────────
app.add_middleware(AuthMiddleware)
app.add_middleware(RequestIDMiddleware)

# ── Static file serving for uploaded avatars ───────────────────────────────────
os.makedirs(settings.upload_dir, exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


# ── Exception handlers ─────────────────────────────────────────────────────────
from starlette.exceptions import HTTPException as StarletteHTTPException
from sqlalchemy.exc import SQLAlchemyError


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "detail": exc.errors(),
            "error": "validation_error",
            "request_id": getattr(request.state, "request_id", ""),
        },
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "detail": exc.detail,
            "error": "http_error",
            "request_id": getattr(request.state, "request_id", ""),
        },
        headers=exc.headers,
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    return JSONResponse(
        status_code=400,
        content={
            "detail": "Database error or integrity violation",
            "error": "database_error",
            "request_id": getattr(request.state, "request_id", ""),
        },
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "error": "server_error",
            "request_id": getattr(request.state, "request_id", ""),
        },
    )


# ── Health ─────────────────────────────────────────────────────────────────────
@app.get("/health", tags=["health"])
async def health():
    """Basic health check — fast, suitable for load-balancer probes."""
    database_connected = await check_database_connection()
    redis_connected = await check_redis_connection()
    return {
        "status": "ok" if (database_connected and redis_connected) else "degraded",
        "version": "1.0.0",
        "database": {"connected": database_connected},
        "redis": {"connected": redis_connected},
    }


# ── Server Info ────────────────────────────────────────────────────────────────
@app.get("/info", tags=["health"])
async def server_info():
    """
    Detailed server status — database, Redis, WebSocket connections, uptime.
    """
    import platform

    database_connected = await check_database_connection()
    redis_connected = await check_redis_connection()

    uptime_seconds = int(time.time() - _START_TIME)
    uptime_h = uptime_seconds // 3600
    uptime_m = (uptime_seconds % 3600) // 60
    uptime_s = uptime_seconds % 60

    # Redis latency
    redis_latency_ms: float | None = None
    if redis_connected:
        try:
            from app.db.redis import get_redis
            r = await get_redis()
            t0 = time.monotonic()
            await r.ping()
            redis_latency_ms = round((time.monotonic() - t0) * 1000, 2)
        except Exception:
            pass

    # DB latency
    db_latency_ms: float | None = None
    if database_connected:
        try:
            from sqlalchemy import text
            from app.db.session import engine
            t0 = time.monotonic()
            async with engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            db_latency_ms = round((time.monotonic() - t0) * 1000, 2)
        except Exception:
            pass

    return {
        "app": {
            "name": settings.project_name,
            "version": "1.0.0",
            "environment": "development" if settings.debug else "production",
            "debug": settings.debug,
        },
        "uptime": {
            "seconds": uptime_seconds,
            "human": f"{uptime_h}h {uptime_m}m {uptime_s}s",
        },
        "database": {
            "connected": database_connected,
            "latency_ms": db_latency_ms,
        },
        "redis": {
            "connected": redis_connected,
            "latency_ms": redis_latency_ms,
        },
        "websocket": {
            "active_connections": manager.total,
            "online_users": len(manager.online_users()),
        },
        "system": {
            "python": platform.python_version(),
            "platform": platform.system(),
        },
    }


# ── Native WebSocket endpoint ──────────────────────────────────────────────────
@app.websocket("/api/v1/ws")
async def websocket_endpoint(
    websocket: WebSocket,
    token: str = Query(..., description="JWT access token for authentication"),
):
    """
    Native WebSocket endpoint.
    Connect with: ws://host/api/v1/ws?token=<access_token>

    Inbound events (client → server):
      {"event": "ping"}
      {"event": "typing", "data": {"chat_id": "...", "recipient_id": "...", "is_typing": true}}
      {"event": "read_receipt", "data": {"message_id": "...", "chat_id": "...", "sender_id": "..."}}
      {"event": "last_seen"}

    Outbound events (server → client):
      {"event": "pong"}
      {"event": "new_message", "data": {...}}
      {"event": "message_edited", "data": {...}}
      {"event": "message_deleted", "data": {...}}
      {"event": "read_receipt", "data": {...}}
      {"event": "typing", "data": {"chat_id": "...", "user_id": "...", "is_typing": true}}
      {"event": "friend_request", "data": {...}}
      {"event": "friend_request_accepted", "data": {...}}
      {"event": "user_online", "data": {"user_id": "..."}}
      {"event": "user_offline", "data": {"user_id": "...", "last_seen": "..."}}
    """
    # ── Authenticate ───────────────────────────────────────────────────────────
    try:
        payload = decode_token(token)
    except Exception:
        await websocket.close(code=4001, reason="Invalid token")
        return

    if not payload or payload.get("type") != "access":
        await websocket.close(code=4001, reason="Invalid token type")
        return

    user_id: str | None = payload.get("sub")
    if not user_id:
        await websocket.close(code=4001, reason="Missing user identity")
        return

    # ── Connect + broadcast online status ──────────────────────────────────────
    await manager.connect(websocket, user_id)

    # Broadcast online status to actual friends
    try:
        from app.db.session import AsyncSessionLocal
        from app.features.friends.services import FriendsService
        from uuid import UUID as _UUID
        async with AsyncSessionLocal() as _db:
            total, friendships = await FriendsService.get_friends(
                user_id=_UUID(user_id), limit=1000, offset=0, db=_db
            )
            friend_ids = []
            for f in friendships:
                fid = str(f.user_id_2) if str(f.user_id_1) == user_id else str(f.user_id_1)
                friend_ids.append(fid)

            await manager.broadcast_to_friends(
                friend_ids=friend_ids,
                event="user_online",
                data={"user_id": user_id},
            )
    except Exception:
        pass

    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except ValueError:
                continue  # silently ignore malformed messages

            event: str = msg.get("event", "")
            data: dict = msg.get("data", {})

            # ── Handle client-sent events ──────────────────────────────────────
            if event == "ping":
                await websocket.send_text(json.dumps({"event": "pong"}))

            elif event == "typing":
                recipient_id = str(data.get("recipient_id", ""))
                chat_id = str(data.get("chat_id", ""))
                if recipient_id:
                    await manager.send_to_user(
                        recipient_id,
                        "typing",
                        {
                            "chat_id": chat_id,
                            "user_id": user_id,
                            "is_typing": bool(data.get("is_typing", False)),
                        },
                    )

            elif event == "read_receipt":
                # Forward read receipt to the original message sender
                sender_id = str(data.get("sender_id", ""))
                if sender_id and sender_id != user_id:
                    await manager.send_to_user(
                        sender_id,
                        "read_receipt",
                        {
                            "message_id": data.get("message_id"),
                            "chat_id": data.get("chat_id"),
                            "read_by": user_id,
                        },
                    )

            elif event == "last_seen":
                # Heartbeat — update last_seen in DB asynchronously
                try:
                    from app.db.session import AsyncSessionLocal
                    from app.services import user_service as _user_service
                    from uuid import UUID as _UUID
                    async with AsyncSessionLocal() as _db:
                        user_obj = await _user_service.get_user_by_id(_db, _UUID(user_id))
                        if user_obj:
                            await _user_service.update_last_seen(_db, user_obj)
                except Exception:
                    pass

    except WebSocketDisconnect:
        manager.disconnect(websocket, user_id)

        # Update last_seen in DB on disconnect
        try:
            from app.db.session import AsyncSessionLocal
            from app.services import user_service as _user_service
            from uuid import UUID as _UUID
            from datetime import datetime, timezone
            async with AsyncSessionLocal() as _db:
                user_obj = await _user_service.get_user_by_id(_db, _UUID(user_id))
                if user_obj:
                    await _user_service.update_last_seen(_db, user_obj)
        except Exception:
            pass

        # Broadcast offline status to actual friends
        try:
            from app.db.session import AsyncSessionLocal
            from app.features.friends.services import FriendsService
            from uuid import UUID as _UUID
            async with AsyncSessionLocal() as _db:
                total, friendships = await FriendsService.get_friends(
                    user_id=_UUID(user_id), limit=1000, offset=0, db=_db
                )
                friend_ids = []
                for f in friendships:
                    fid = str(f.user_id_2) if str(f.user_id_1) == user_id else str(f.user_id_1)
                    friend_ids.append(fid)

                from datetime import datetime
                await manager.broadcast_to_friends(
                    friend_ids=friend_ids,
                    event="user_offline",
                    data={
                        "user_id": user_id,
                        "last_seen": datetime.utcnow().isoformat() + "Z"
                    },
                )
        except Exception:
            pass


# ── REST Routers ───────────────────────────────────────────────────────────────
# Auth (register, login, refresh, logout, me, change-password, password-reset, email-verify)
app.include_router(auth_router, prefix=settings.api_v1_str)

# Users (me, me/avatar, me/last-seen, search, /{user_id})
app.include_router(users_router, prefix=settings.api_v1_str)

# Chats (message/send, messages/{id}, message/read, message/edit, message/delete, list, message/react)
app.include_router(chat_router, prefix=settings.api_v1_str)

# Friends (search, request/send, requests/pending, request/accept, request/reject, list, remove, block)
app.include_router(friends_router, prefix=settings.api_v1_str)

# Notifications (/, mark-read, mark-all-read, preferences, cleanup)
app.include_router(notifications_router, prefix=settings.api_v1_str)