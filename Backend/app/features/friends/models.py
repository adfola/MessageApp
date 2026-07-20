"""
Friends Feature - Models
SQLAlchemy models for friend management
"""

from datetime import datetime
from enum import Enum
from uuid import UUID

from sqlalchemy import Column, DateTime, String, Enum as SQLEnum, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID

from app.db.base import Base
import uuid


class FriendRequestStatus(str, Enum):
    """Friend request status enumeration."""

    PENDING = "pending"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    BLOCKED = "blocked"


class FriendRequest(Base):
    """Friend request model."""

    __tablename__ = "friend_requests"
    __table_args__ = (
        UniqueConstraint(
            "sender_id", "receiver_id", name="uq_friend_requests_sender_receiver"
        ),
    )

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    sender_id = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    receiver_id = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    
    status = Column(
        SQLEnum(FriendRequestStatus),
        default=FriendRequestStatus.PENDING,
        nullable=False,
        index=True,
    )
    
    message = Column(String(500), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    responded_at = Column(DateTime, nullable=True)
    
    # Foreign keys
    # sender_id -> users.id
    # receiver_id -> users.id


class Friendship(Base):
    """Friendship model (accepted friend relationships)."""

    __tablename__ = "friendships"
    __table_args__ = (
        UniqueConstraint(
            "user_id_1", "user_id_2", name="uq_friendships_users"
        ),
    )

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    
    # Always store in order: min_id, max_id to avoid duplicates
    user_id_1 = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    user_id_2 = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class BlockedUser(Base):
    """Blocked users model."""

    __tablename__ = "blocked_users"
    __table_args__ = (
        UniqueConstraint(
            "blocker_id", "blocked_id", name="uq_blocked_users_blocker_blocked"
        ),
    )

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    blocker_id = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    blocked_id = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    
    reason = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
