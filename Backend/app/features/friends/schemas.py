"""
Friends Feature - Schemas
Pydantic models for friend management
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


# ── Request Schemas ───────────────────────────────────────────────────────────

class SendFriendRequestRequest(BaseModel):
    """Send friend request."""

    receiver_id: UUID
    message: Optional[str] = Field(None, max_length=500)


class RespondFriendRequestRequest(BaseModel):
    """Respond to friend request."""

    request_id: UUID
    accept: bool = Field(...)


class BlockUserRequest(BaseModel):
    """Block a user."""

    user_id: UUID
    reason: Optional[str] = Field(None, max_length=255)


class UnblockUserRequest(BaseModel):
    """Unblock a user."""

    user_id: UUID


class CancelFriendRequestRequest(BaseModel):
    """Cancel a friend request request."""

    request_id: UUID



class SearchFriendsRequest(BaseModel):
    """Search for friends."""

    query: str = Field(..., min_length=1, max_length=100)
    limit: int = Field(10, ge=1, le=100)
    offset: int = Field(0, ge=0)


# ── Response Schemas ──────────────────────────────────────────────────────────

class UserPreview(BaseModel):
    """Preview of user for friend lists."""

    id: UUID
    username: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    avatar_url: Optional[str] = None
    is_online: bool
    last_seen: Optional[datetime] = None

    class Config:
        from_attributes = True


class FriendRequestRead(BaseModel):
    """Friend request response."""

    id: UUID
    sender: UserPreview
    receiver_id: UUID
    status: str
    message: Optional[str] = None
    created_at: datetime
    responded_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class FriendshipRead(BaseModel):
    """Friendship response."""

    id: UUID
    friend: UserPreview
    created_at: datetime

    class Config:
        from_attributes = True


class FriendListResponse(BaseModel):
    """List of friends response."""

    total: int
    items: list[FriendshipRead]


class FriendRequestsResponse(BaseModel):
    """Friend requests response."""

    pending_count: int
    items: list[FriendRequestRead]


class SendFriendRequestResponse(BaseModel):
    """Send friend request response."""

    message: str
    request_id: UUID


class BlockUserResponse(BaseModel):
    """Block user response."""

    message: str
    success: bool
