"""
Users Feature - Routes
Handles user profile management, search, and avatar uploads.
All routes mounted at /api/v1/users
"""

import uuid
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_current_user_optional
from app.db.redis import get_redis
from app.db.session import get_db
from app.features.auth.models import User
from app.schemas.user import UpdateProfileRequest, UserRead, UserPublic
from app.services import user_service

from app.core.cache import cache_service, USER_PROFILE_TTL

router = APIRouter(prefix="/users", tags=["users"])


# ── Current User Profile ──────────────────────────────────────────────────────

@router.get("/me", response_model=UserRead)
async def get_me(current_user: User = Depends(get_current_user)):
    """Return the authenticated user's own profile."""
    cache_key = f"user:profile:{current_user.id}"
    cached = await cache_service.get(cache_key)
    if cached:
        return cached
    user_data = UserRead.model_validate(current_user).model_dump(mode="json")
    await cache_service.set(cache_key, user_data, USER_PROFILE_TTL)
    return user_data


@router.patch("/me", response_model=UserRead)
async def update_me(
    data: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    """Update the authenticated user's own profile."""
    updated = await user_service.update_profile(db, redis, current_user, data)
    await cache_service.invalidate_user_cache(str(current_user.id))
    return updated


# ── Avatar Upload ─────────────────────────────────────────────────────────────

@router.post("/me/avatar", response_model=UserRead)
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    redis=Depends(get_redis),
):
    """Upload or replace the authenticated user's profile picture."""
    await user_service.upload_avatar(db, redis, current_user, file)
    await db.refresh(current_user)
    await cache_service.invalidate_user_cache(str(current_user.id))
    return current_user


# ── Last Seen Ping ────────────────────────────────────────────────────────────

@router.put("/me/last-seen", status_code=status.HTTP_204_NO_CONTENT)
async def update_last_seen(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Periodic ping — updates the user's last_seen timestamp."""
    await user_service.update_last_seen(db, current_user)


# ── User Search ───────────────────────────────────────────────────────────────

@router.get("/search", response_model=list[UserPublic])
async def search_users(
    q: str,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Search for users by username, name, or email."""
    users = await user_service.search_users(db, q, current_user.id, limit)
    return [UserPublic.model_validate(u) for u in users]


# ── Get User by ID ────────────────────────────────────────────────────────────

@router.get("/{user_id}", response_model=UserPublic)
async def get_user(
    user_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return the public profile of any user by ID."""
    user = await user_service.get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return UserPublic.model_validate(user)
