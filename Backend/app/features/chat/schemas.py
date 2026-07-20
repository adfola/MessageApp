"""
Chat Feature - Schemas
Pydantic models for chat functionality
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field
from app.schemas.user import UserPublic


# ── Request Schemas ───────────────────────────────────────────────────────────

class SendMessageRequest(BaseModel):
    """Send a message."""

    recipient_id: UUID
    content: str = Field(..., min_length=1, max_length=4000)
    attachment_url: Optional[str] = None
    attachment_type: Optional[str] = None


class EditMessageRequest(BaseModel):
    """Edit a message."""

    message_id: UUID
    content: str = Field(..., min_length=1, max_length=4000)


class DeleteMessageRequest(BaseModel):
    """Delete a message."""

    message_id: UUID


class MarkMessageReadRequest(BaseModel):
    """Mark message as read."""

    message_id: UUID


class GetMessagesRequest(BaseModel):
    """Get messages from a chat."""

    chat_id: UUID
    limit: int = Field(50, ge=1, le=100)
    offset: int = Field(0, ge=0)


class AddReactionRequest(BaseModel):
    """Add emoji reaction to message."""

    message_id: UUID
    emoji: str = Field(..., max_length=10)


class ClearChatRequest(BaseModel):
    """Clear all messages in a chat."""
    chat_id: UUID


class ArchiveChatRequest(BaseModel):
    """Archive or unarchive a chat."""
    chat_id: UUID
    archived: bool = True


class BlockUserRequest(BaseModel):
    """Block or unblock a user."""
    user_id: UUID
    blocked: bool = True


# ── Response Schemas ──────────────────────────────────────────────────────────

class MessageRead(BaseModel):
    """Message response."""

    id: UUID
    chat_id: UUID
    sender_id: UUID
    content: str
    attachment_url: Optional[str] = None
    attachment_type: Optional[str] = None
    is_read: bool
    read_at: Optional[datetime] = None
    is_edited: bool
    edited_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ReactionRead(BaseModel):
    """Emoji reaction response."""

    id: UUID
    message_id: UUID
    user_id: UUID
    emoji: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatRead(BaseModel):
    """Chat/Conversation response."""

    id: UUID
    participant_1_id: UUID
    participant_2_id: UUID
    participants: list[UserPublic] = []
    created_at: datetime
    last_message_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ChatWithLastMessageRead(BaseModel):
    """Chat with last message included."""

    id: UUID
    participant_1_id: UUID
    participant_2_id: UUID
    participants: list[UserPublic] = []
    last_message: Optional[MessageRead] = None
    unread_count: int = 0
    created_at: datetime
    last_message_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class MessagesListResponse(BaseModel):
    """List of messages response."""

    total: int
    items: list[MessageRead]


class ChatsListResponse(BaseModel):
    """List of chats response."""

    total: int
    items: list[ChatWithLastMessageRead]


class SendMessageResponse(BaseModel):
    """Send message response."""

    message: MessageRead


class MessageDeletedResponse(BaseModel):
    """Message deleted response."""

    message: str
    success: bool
