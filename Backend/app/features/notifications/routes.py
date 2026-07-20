"""
Notifications Feature - Routes
API endpoints for notifications
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user
from app.features.auth.models import User
from app.features.notifications.schemas import (
    MarkNotificationReadRequest,
    UpdateNotificationPreferencesRequest,
    NotificationsListResponse,
    NotificationPreferenceRead,
    NotificationRead,
)
from app.features.notifications.services import NotificationService

router = APIRouter(prefix="/notifications", tags=["notifications"])


# ── Get Notifications ────────────────────────────────────────────────────────

@router.get("/", response_model=NotificationsListResponse)
async def get_notifications(
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get all notifications for current user.
    """
    total, unread_count, notifications = await NotificationService.get_notifications(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
        db=db,
    )

    return NotificationsListResponse(
        total=total,
        unread_count=unread_count,
        items=[NotificationRead.model_validate(n) for n in notifications],
    )


# ── Mark Notification as Read ────────────────────────────────────────────────

@router.post("/mark-read", status_code=status.HTTP_200_OK)
async def mark_notification_read(
    payload: MarkNotificationReadRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Mark notification as read.
    """
    await NotificationService.mark_as_read(
        notification_id=payload.notification_id,
        user_id=current_user.id,
        db=db,
    )

    return {"message": "Notification marked as read"}


# ── Mark All as Read ─────────────────────────────────────────────────────────

@router.post("/mark-all-read", status_code=status.HTTP_200_OK)
async def mark_all_notifications_read(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Mark all notifications as read.
    """
    await NotificationService.mark_all_as_read(
        user_id=current_user.id,
        db=db,
    )

    return {"message": "All notifications marked as read"}


# ── Get Notification Preferences ─────────────────────────────────────────────

@router.get("/preferences", response_model=NotificationPreferenceRead)
async def get_notification_preferences(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get notification preferences for current user.
    """
    prefs = await NotificationService.get_or_create_preferences(
        user_id=current_user.id,
        db=db,
    )

    return NotificationPreferenceRead.model_validate(prefs)


# ── Update Notification Preferences ──────────────────────────────────────────

@router.put("/preferences", response_model=NotificationPreferenceRead)
async def update_notification_preferences(
    payload: UpdateNotificationPreferencesRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Update notification preferences.
    """
    prefs = await NotificationService.update_preferences(
        user_id=current_user.id,
        friend_requests=payload.friend_requests,
        friend_requests_accepted=payload.friend_requests_accepted,
        new_messages=payload.new_messages,
        user_online_offline=payload.user_online_offline,
        push_notifications=payload.push_notifications,
        email_notifications=payload.email_notifications,
        quiet_hours_enabled=payload.quiet_hours_enabled,
        quiet_hours_start=payload.quiet_hours_start,
        quiet_hours_end=payload.quiet_hours_end,
        db=db,
    )

    return NotificationPreferenceRead.model_validate(prefs)


# ── Cleanup Old Notifications ────────────────────────────────────────────────

@router.delete("/cleanup", status_code=status.HTTP_200_OK)
async def cleanup_old_notifications(
    days: int = 30,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete old notifications (older than specified days).
    """
    deleted_count = await NotificationService.delete_old_notifications(
        user_id=current_user.id,
        days=days,
        db=db,
    )

    return {
        "message": f"Deleted {deleted_count} old notifications",
        "deleted_count": deleted_count,
    }
