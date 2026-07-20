"""
Notifications Feature - Models
SQLAlchemy models for notifications
"""

from datetime import datetime
from enum import Enum
from uuid import UUID

from sqlalchemy import Column, String, DateTime, Boolean, Text, Enum as SQLEnum, Index
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID

from app.db.base import Base
import uuid


class NotificationType(str, Enum):
    """Notification type enumeration."""

    FRIEND_REQUEST = "friend_request"
    FRIEND_REQUEST_ACCEPTED = "friend_request_accepted"
    NEW_MESSAGE = "new_message"
    MESSAGE_READ = "message_read"
    USER_ONLINE = "user_online"
    USER_OFFLINE = "user_offline"
    FRIEND_REMOVED = "friend_removed"


class Notification(Base):
    """Notification model."""

    __tablename__ = "notifications"
    __table_args__ = (
        Index("idx_notifications_user_created", "recipient_id", "created_at"),
        Index("idx_notifications_unread", "recipient_id", "is_read"),
    )

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    
    recipient_id = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    sender_id = Column(PostgresUUID(as_uuid=True), nullable=True)  # Who triggered notification
    
    type = Column(
        SQLEnum(NotificationType),
        nullable=False,
        index=True,
    )
    
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=True)
    
    # Related object IDs
    related_user_id = Column(PostgresUUID(as_uuid=True), nullable=True)
    related_chat_id = Column(PostgresUUID(as_uuid=True), nullable=True)
    related_message_id = Column(PostgresUUID(as_uuid=True), nullable=True)
    
    # Status
    is_read = Column(Boolean, default=False, index=True)
    read_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)


class NotificationPreference(Base):
    """User notification preferences."""

    __tablename__ = "notification_preferences"

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(PostgresUUID(as_uuid=True), nullable=False, unique=True, index=True)
    
    # Notification toggles
    friend_requests = Column(Boolean, default=True)
    friend_requests_accepted = Column(Boolean, default=True)
    new_messages = Column(Boolean, default=True)
    user_online_offline = Column(Boolean, default=False)
    
    # Delivery methods
    push_notifications = Column(Boolean, default=True)
    email_notifications = Column(Boolean, default=True)
    
    # Quiet hours
    quiet_hours_enabled = Column(Boolean, default=False)
    quiet_hours_start = Column(String(5), nullable=True)  # HH:MM format
    quiet_hours_end = Column(String(5), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
