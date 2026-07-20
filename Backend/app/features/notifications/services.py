"""
Notifications Feature - Services
Business logic for notifications
"""

from datetime import datetime
from typing import Optional, Tuple, List
from uuid import UUID

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.features.notifications.models import (
    Notification,
    NotificationPreference,
    NotificationType,
)


class NotificationService:
    """Notification service with business logic."""

    @staticmethod
    async def create_notification(
        recipient_id: UUID,
        notification_type: NotificationType,
        title: str,
        message: Optional[str] = None,
        sender_id: Optional[UUID] = None,
        related_user_id: Optional[UUID] = None,
        related_chat_id: Optional[UUID] = None,
        related_message_id: Optional[UUID] = None,
        db: AsyncSession = None,
    ) -> Notification:
        """
        Create a new notification.

        Args:
            recipient_id: Recipient user ID
            notification_type: Type of notification
            title: Notification title
            message: Optional message body
            sender_id: Who triggered the notification
            related_user_id: Related user ID
            related_chat_id: Related chat ID
            related_message_id: Related message ID
            db: Database session

        Returns:
            Created Notification
        """
        # Check notification preferences
        if db:
            prefs = await NotificationService.get_preferences(recipient_id, db)
            if not await NotificationService.should_notify(notification_type, prefs):
                return None

        notification = Notification(
            recipient_id=recipient_id,
            sender_id=sender_id,
            type=notification_type,
            title=title,
            message=message,
            related_user_id=related_user_id,
            related_chat_id=related_chat_id,
            related_message_id=related_message_id,
        )

        if db:
            db.add(notification)
            await db.commit()
            await db.refresh(notification)

        return notification

    @staticmethod
    async def get_notifications(
        user_id: UUID,
        limit: int,
        offset: int,
        db: AsyncSession,
    ) -> Tuple[int, int, List[Notification]]:
        """
        Get notifications for a user.

        Args:
            user_id: User ID
            limit: Result limit
            offset: Result offset
            db: Database session

        Returns:
            Tuple of (total_count, unread_count, notifications)
        """
        # Get total count
        count_result = await db.execute(
            select(func.count(Notification.id)).where(
                Notification.recipient_id == user_id
            )
        )
        total = count_result.scalar() or 0

        # Get unread count
        unread_result = await db.execute(
            select(func.count(Notification.id)).where(
                and_(
                    Notification.recipient_id == user_id,
                    Notification.is_read == False,
                )
            )
        )
        unread_count = unread_result.scalar() or 0

        # Get notifications
        result = await db.execute(
            select(Notification)
            .where(Notification.recipient_id == user_id)
            .order_by(Notification.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        notifications = result.scalars().all()
        return total, unread_count, notifications

    @staticmethod
    async def mark_as_read(
        notification_id: UUID,
        user_id: UUID,
        db: AsyncSession,
    ) -> Notification:
        """
        Mark notification as read.

        Args:
            notification_id: Notification ID
            user_id: Current user ID
            db: Database session

        Returns:
            Updated Notification

        Raises:
            HTTPException: If notification not found or permission denied
        """
        result = await db.execute(
            select(Notification).where(Notification.id == notification_id)
        )
        notification = result.scalar_one_or_none()

        if not notification:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Notification not found",
            )

        if notification.recipient_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to mark this notification",
            )

        notification.is_read = True
        notification.read_at = datetime.utcnow()
        await db.commit()
        await db.refresh(notification)
        return notification

    @staticmethod
    async def mark_all_as_read(
        user_id: UUID,
        db: AsyncSession,
    ) -> None:
        """Mark all notifications as read."""
        result = await db.execute(
            select(Notification).where(
                and_(
                    Notification.recipient_id == user_id,
                    Notification.is_read == False,
                )
            )
        )
        notifications = result.scalars().all()

        for notification in notifications:
            notification.is_read = True
            notification.read_at = datetime.utcnow()

        await db.commit()

    @staticmethod
    async def get_or_create_preferences(
        user_id: UUID,
        db: AsyncSession,
    ) -> NotificationPreference:
        """Get or create notification preferences for user."""
        result = await db.execute(
            select(NotificationPreference).where(
                NotificationPreference.user_id == user_id
            )
        )
        prefs = result.scalar_one_or_none()

        if prefs:
            return prefs

        # Create default preferences
        prefs = NotificationPreference(user_id=user_id)
        db.add(prefs)
        await db.commit()
        await db.refresh(prefs)
        return prefs

    @staticmethod
    async def get_preferences(
        user_id: UUID,
        db: AsyncSession,
    ) -> Optional[NotificationPreference]:
        """Get notification preferences."""
        result = await db.execute(
            select(NotificationPreference).where(
                NotificationPreference.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def update_preferences(
        user_id: UUID,
        friend_requests: Optional[bool] = None,
        friend_requests_accepted: Optional[bool] = None,
        new_messages: Optional[bool] = None,
        user_online_offline: Optional[bool] = None,
        push_notifications: Optional[bool] = None,
        email_notifications: Optional[bool] = None,
        quiet_hours_enabled: Optional[bool] = None,
        quiet_hours_start: Optional[str] = None,
        quiet_hours_end: Optional[str] = None,
        db: AsyncSession = None,
    ) -> NotificationPreference:
        """Update notification preferences."""
        prefs = await NotificationService.get_or_create_preferences(user_id, db)

        if friend_requests is not None:
            prefs.friend_requests = friend_requests
        if friend_requests_accepted is not None:
            prefs.friend_requests_accepted = friend_requests_accepted
        if new_messages is not None:
            prefs.new_messages = new_messages
        if user_online_offline is not None:
            prefs.user_online_offline = user_online_offline
        if push_notifications is not None:
            prefs.push_notifications = push_notifications
        if email_notifications is not None:
            prefs.email_notifications = email_notifications
        if quiet_hours_enabled is not None:
            prefs.quiet_hours_enabled = quiet_hours_enabled
        if quiet_hours_start is not None:
            prefs.quiet_hours_start = quiet_hours_start
        if quiet_hours_end is not None:
            prefs.quiet_hours_end = quiet_hours_end

        prefs.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(prefs)
        return prefs

    @staticmethod
    async def should_notify(
        notification_type: NotificationType,
        prefs: Optional[NotificationPreference],
    ) -> bool:
        """Check if notification should be sent based on preferences."""
        if not prefs:
            return True

        notification_map = {
            NotificationType.FRIEND_REQUEST: prefs.friend_requests,
            NotificationType.FRIEND_REQUEST_ACCEPTED: prefs.friend_requests_accepted,
            NotificationType.NEW_MESSAGE: prefs.new_messages,
            NotificationType.USER_ONLINE: prefs.user_online_offline,
            NotificationType.USER_OFFLINE: prefs.user_online_offline,
            NotificationType.MESSAGE_READ: prefs.new_messages,
            NotificationType.FRIEND_REMOVED: prefs.friend_requests,
        }

        return notification_map.get(notification_type, True)

    @staticmethod
    async def delete_old_notifications(
        user_id: UUID,
        days: int = 30,
        db: AsyncSession = None,
    ) -> int:
        """Delete notifications older than specified days."""
        from datetime import timedelta

        cutoff_date = datetime.utcnow() - timedelta(days=days)

        result = await db.execute(
            select(Notification).where(
                and_(
                    Notification.recipient_id == user_id,
                    Notification.created_at < cutoff_date,
                )
            )
        )
        notifications = result.scalars().all()

        for notification in notifications:
            await db.delete(notification)

        await db.commit()
        return len(notifications)
