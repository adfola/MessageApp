"""
Notifications Feature - Schemas
Pydantic models for notifications
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


# ── Request Schemas ───────────────────────────────────────────────────────────

class MarkNotificationReadRequest(BaseModel):
    """Mark notification as read."""

    notification_id: UUID


class UpdateNotificationPreferencesRequest(BaseModel):
    """Update notification preferences."""

    friend_requests: bool = True
    friend_requests_accepted: bool = True
    new_messages: bool = True
    user_online_offline: bool = False
    push_notifications: bool = True
    email_notifications: bool = True
    quiet_hours_enabled: bool = False
    quiet_hours_start: Optional[str] = None  # HH:MM
    quiet_hours_end: Optional[str] = None    # HH:MM


# ── Response Schemas ──────────────────────────────────────────────────────────

class NotificationRead(BaseModel):
    """Notification response."""

    id: UUID
    recipient_id: UUID
    sender_id: Optional[UUID] = None
    type: str
    title: str
    message: Optional[str] = None
    related_user_id: Optional[UUID] = None
    related_chat_id: Optional[UUID] = None
    related_message_id: Optional[UUID] = None
    is_read: bool
    read_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class NotificationsListResponse(BaseModel):
    """List of notifications response."""

    total: int
    unread_count: int
    items: list[NotificationRead]


class NotificationPreferenceRead(BaseModel):
    """Notification preferences response."""

    user_id: UUID
    friend_requests: bool
    friend_requests_accepted: bool
    new_messages: bool
    user_online_offline: bool
    push_notifications: bool
    email_notifications: bool
    quiet_hours_enabled: bool
    quiet_hours_start: Optional[str] = None
    quiet_hours_end: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
