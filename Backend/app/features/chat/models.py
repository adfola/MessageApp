"""
Chat Feature - Models
SQLAlchemy models for chat functionality
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy import Column, String, DateTime, Boolean, ForeignKey, Text, Index
from sqlalchemy.dialects.postgresql import UUID as PostgresUUID

from app.db.base import Base
import uuid


class Chat(Base):
    """Chat/Conversation model for direct messages between two users."""

    __tablename__ = "chats"
    __table_args__ = (
        Index("idx_chats_participants", "participant_1_id", "participant_2_id", unique=True),
    )

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    
    # Store in order: min_id, max_id to ensure uniqueness
    participant_1_id = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    participant_2_id = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    last_message_at = Column(DateTime, nullable=True, index=True)
    is_archived_by_1 = Column(Boolean, default=False)  # participant_1 archived
    is_archived_by_2 = Column(Boolean, default=False)  # participant_2 archived


class Message(Base):
    """Chat message model."""

    __tablename__ = "messages"
    __table_args__ = (
        Index("idx_messages_chat_created", "chat_id", "created_at"),
        Index("idx_messages_sender", "sender_id"),
    )

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    chat_id = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    sender_id = Column(PostgresUUID(as_uuid=True), nullable=False)
    
    content_encrypted = Column("content", Text, nullable=False)
    
    @property
    def content(self) -> str:
        from app.core.security import decrypt_message_content
        return decrypt_message_content(self.content_encrypted)
        
    @content.setter
    def content(self, value: str) -> None:
        from app.core.security import encrypt_message_content
        self.content_encrypted = encrypt_message_content(value)
    
    # Media attachments
    attachment_url = Column(String(500), nullable=True)
    attachment_type = Column(String(50), nullable=True)  # image, video, file, etc.
    
    # Message status
    is_read = Column(Boolean, default=False, index=True)
    read_at = Column(DateTime, nullable=True)
    
    # Editing
    is_edited = Column(Boolean, default=False)
    edited_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class MessageReaction(Base):
    """Emoji reactions on messages."""

    __tablename__ = "message_reactions"
    __table_args__ = (
        Index("idx_reactions_message_user", "message_id", "user_id", unique=True),
    )

    id = Column(PostgresUUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    message_id = Column(PostgresUUID(as_uuid=True), nullable=False, index=True)
    user_id = Column(PostgresUUID(as_uuid=True), nullable=False)
    
    emoji = Column(String(10), nullable=False)
    
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

