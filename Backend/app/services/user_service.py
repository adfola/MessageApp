import asyncio
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Sequence
import cloudinary.uploader
import app.core.cloudinary
from fastapi import HTTPException, UploadFile, status
from redis.asyncio import Redis
from sqlalchemy import select, or_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.features.auth.models import User
from app.schemas.user import UpdateProfileRequest

SESSION_CACHE_PREFIX = "session_cache:"
CACHE_TTL_SECONDS = 5 * 60  # 5 minutes


# ── Cache helpers ─────────────────────────────────────────────────────────────

def _cache_key(user_id: str) -> str:
    return f"{SESSION_CACHE_PREFIX}{user_id}"


async def get_cached_user(redis: Redis, user_id: str) -> dict | None:
    try:
        raw = await redis.get(_cache_key(user_id))
        if raw:
            return json.loads(raw)
    except Exception:
        pass
    return None


async def cache_user(redis: Redis, user_id: str, user_data: dict) -> None:
    try:
        await redis.set(_cache_key(user_id), json.dumps(user_data), ex=CACHE_TTL_SECONDS)
    except Exception:
        pass


async def invalidate_user_cache(redis: Redis, user_id: str) -> None:
    try:
        await redis.delete(_cache_key(user_id))
    except Exception:
        pass


# ── Fetch by ID ───────────────────────────────────────────────────────────────

async def get_user_by_id(db: AsyncSession, user_id: uuid.UUID) -> User | None:
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


# ── Update Profile ────────────────────────────────────────────────────────────

async def update_profile(
    db: AsyncSession,
    redis: Redis,
    user: User,
    data: UpdateProfileRequest,
) -> User:
    if data.first_name is not None:
        user.first_name = data.first_name.strip() or None
    if data.last_name is not None:
        user.last_name = data.last_name.strip() or None
    if data.bio is not None:
        user.bio = data.bio.strip() or None
    if data.phone_number is not None:
        user.phone_number = data.phone_number.strip() or None
    if data.status_text is not None:
        user.status_text = data.status_text.strip() or "Hey there! I am using SecureChat."
    if data.public_key is not None:
        user.public_key = data.public_key.strip() or None
    if data.username is not None:
        username_val = data.username.strip()
        if username_val and username_val != user.username:
            # Check uniqueness
            result = await db.execute(select(User).where(User.username == username_val))
            if result.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Username is already taken",
                )
            user.username = username_val

    await db.commit()
    await db.refresh(user)
    await invalidate_user_cache(redis, str(user.id))
    return user


# ── Last Seen ─────────────────────────────────────────────────────────────────

async def update_last_seen(db: AsyncSession, user: User) -> None:
    user.last_seen = datetime.now(timezone.utc)
    await db.commit()


# ── Avatar Upload ─────────────────────────────────────────────────────────────

async def upload_avatar(
    db: AsyncSession,
    redis: Redis,
    user: User,
    file: UploadFile,
) -> str:
    # Validate content type
    if file.content_type not in settings.allowed_avatar_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file type '{file.content_type}'. "
                   f"Allowed: {', '.join(settings.allowed_avatar_types)}",
        )

    # Read and check size
    content = await file.read()
    max_bytes = settings.max_avatar_size_mb * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max size is {settings.max_avatar_size_mb}MB",
        )

    # Delete old avatar from Cloudinary if it exists
    if getattr(user, "avatar_public_id", None):
        try:
            await asyncio.to_thread(
                cloudinary.uploader.destroy,
                user.avatar_public_id,
                invalidate=True,
            )
        except Exception as e:
            # log or ignore
            pass

    # Upload new file to Cloudinary in a background thread to prevent blocking
    try:
        upload_result = await asyncio.to_thread(
            cloudinary.uploader.upload,
            content,
            folder="messageapp/avatars",
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload image to Cloudinary: {str(e)}",
        )

    secure_url = upload_result.get("secure_url")
    public_id = upload_result.get("public_id")

    if not secure_url or not public_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Cloudinary did not return a valid upload result",
        )

    # Update user record
    user.avatar_url = secure_url
    user.avatar_public_id = public_id
    await db.commit()
    await db.refresh(user)
    await invalidate_user_cache(redis, str(user.id))

    return user.avatar_url


# ── Search Users ──────────────────────────────────────────────────────────────

async def search_users(
    db: AsyncSession,
    query: str,
    current_user_id: uuid.UUID,
    limit: int = 20,
) -> Sequence[User]:
    if not query or len(query.strip()) < 2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Search query must be at least 2 characters",
        )

    q = f"%{query.strip().lower()}%"
    result = await db.execute(
        select(User)
        .where(
            User.id != current_user_id,
            User.is_active.is_(True),
            or_(
                func.lower(User.username).like(q),
                func.lower(User.first_name).like(q),
                func.lower(User.last_name).like(q),
                func.lower(User.email).like(q),
            ),
        )
        .limit(limit)
    )
    return result.scalars().all()
