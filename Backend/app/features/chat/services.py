"""
Chat Feature - Services
Business logic for chat functionality
"""

from datetime import datetime
from typing import Optional, Tuple, List
from uuid import UUID

from sqlalchemy import select, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.features.auth.models import User
from app.features.chat.models import Chat, Message, MessageReaction
from app.features.friends.services import FriendsService


class ChatService:
    """Chat service with business logic."""

    @staticmethod
    async def get_or_create_chat(
        user_id_1: UUID,
        user_id_2: UUID,
        db: AsyncSession,
    ) -> Chat:
        """
        Get existing chat or create new one.

        Args:
            user_id_1: First user ID
            user_id_2: Second user ID
            db: Database session

        Returns:
            Chat object
        """
        # Ensure consistent ordering
        min_id = min(user_id_1, user_id_2)
        max_id = max(user_id_1, user_id_2)

        # Find existing chat
        result = await db.execute(
            select(Chat).where(
                and_(
                    Chat.participant_1_id == min_id,
                    Chat.participant_2_id == max_id,
                )
            )
        )
        chat = result.scalar_one_or_none()

        if chat:
            return chat

        # Create new chat
        chat = Chat(
            participant_1_id=min_id,
            participant_2_id=max_id,
        )
        db.add(chat)
        await db.commit()
        await db.refresh(chat)
        return chat

    @staticmethod
    async def send_message(
        sender_id: UUID,
        recipient_id: UUID,
        content: str,
        attachment_url: Optional[str],
        attachment_type: Optional[str],
        db: AsyncSession,
    ) -> Message:
        """
        Send a message.

        Args:
            sender_id: Sender user ID
            recipient_id: Recipient user ID
            content: Message content
            attachment_url: Optional attachment URL
            attachment_type: Optional attachment type
            db: Database session

        Returns:
            Created Message

        Raises:
            HTTPException: If message cannot be sent
        """
        # Check if users are friends
        is_friend = await FriendsService.are_friends(sender_id, recipient_id, db)
        if not is_friend:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only message friends",
            )

        # Check if blocked
        is_blocked = await FriendsService.is_user_blocked(recipient_id, sender_id, db)
        if is_blocked:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot send message to this user",
            )

        # Get or create chat
        chat = await ChatService.get_or_create_chat(sender_id, recipient_id, db)

        # Create message
        message = Message(
            chat_id=chat.id,
            sender_id=sender_id,
            content=content,
            attachment_url=attachment_url,
            attachment_type=attachment_type,
        )
        db.add(message)

        # Update chat's last_message_at
        chat.last_message_at = datetime.utcnow()

        await db.commit()
        await db.refresh(message)
        return message

    @staticmethod
    async def get_messages(
        chat_id: UUID,
        user_id: UUID,
        limit: int,
        offset: int,
        db: AsyncSession,
    ) -> Tuple[int, List[Message]]:
        """
        Get messages from a chat.

        Args:
            chat_id: Chat ID
            user_id: Current user ID (for permission check)
            limit: Result limit
            offset: Result offset
            db: Database session

        Returns:
            Tuple of (total_count, messages)

        Raises:
            HTTPException: If user is not part of chat
        """
        # Verify user is part of chat
        result = await db.execute(
            select(Chat).where(
                and_(
                    Chat.id == chat_id,
                    or_(
                        Chat.participant_1_id == user_id,
                        Chat.participant_2_id == user_id,
                    ),
                )
            )
        )
        chat = result.scalar_one_or_none()

        if not chat:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view this chat",
            )

        # Get total count
        count_result = await db.execute(
            select(func.count(Message.id)).where(Message.chat_id == chat_id)
        )
        total = count_result.scalar() or 0

        # Get messages (ordered by newest first)
        result = await db.execute(
            select(Message)
            .where(Message.chat_id == chat_id)
            .order_by(Message.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        messages = list(reversed(result.scalars().all()))
        return total, messages

    @staticmethod
    async def mark_message_read(
        message_id: UUID,
        user_id: UUID,
        db: AsyncSession,
    ) -> Message:
        """
        Mark message as read.

        Args:
            message_id: Message ID
            user_id: Current user ID
            db: Database session

        Returns:
            Updated Message

        Raises:
            HTTPException: If message not found or permission denied
        """
        result = await db.execute(
            select(Message).where(Message.id == message_id)
        )
        message = result.scalar_one_or_none()

        if not message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found",
            )

        # Verify user has access to this message
        result = await db.execute(
            select(Chat).where(
                and_(
                    Chat.id == message.chat_id,
                    or_(
                        Chat.participant_1_id == user_id,
                        Chat.participant_2_id == user_id,
                    ),
                )
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to read this message",
            )

        if not message.is_read:
            message.is_read = True
            message.read_at = datetime.utcnow()
            await db.commit()
            await db.refresh(message)

        return message

    @staticmethod
    async def edit_message(
        message_id: UUID,
        user_id: UUID,
        new_content: str,
        db: AsyncSession,
    ) -> Message:
        """
        Edit a message.

        Args:
            message_id: Message ID
            user_id: Current user ID (must be sender)
            new_content: New message content
            db: Database session

        Returns:
            Updated Message

        Raises:
            HTTPException: If message not found or permission denied
        """
        result = await db.execute(
            select(Message).where(Message.id == message_id)
        )
        message = result.scalar_one_or_none()

        if not message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found",
            )

        if message.sender_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only edit your own messages",
            )

        message.content = new_content
        message.is_edited = True
        message.edited_at = datetime.utcnow()
        await db.commit()
        await db.refresh(message)
        return message

    @staticmethod
    async def delete_message(
        message_id: UUID,
        user_id: UUID,
        db: AsyncSession,
    ) -> None:
        """
        Delete a message.

        Args:
            message_id: Message ID
            user_id: Current user ID (must be sender)
            db: Database session

        Raises:
            HTTPException: If message not found or permission denied
        """
        result = await db.execute(
            select(Message).where(Message.id == message_id)
        )
        message = result.scalar_one_or_none()

        if not message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found",
            )

        if message.sender_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Can only delete your own messages",
            )

        await db.delete(message)
        await db.commit()

    @staticmethod
    async def get_user_chats(
        user_id: UUID,
        limit: int,
        offset: int,
        db: AsyncSession,
    ) -> Tuple[int, List[Chat]]:
        """
        Get all chats for a user.

        Args:
            user_id: User ID
            limit: Result limit
            offset: Result offset
            db: Database session

        Returns:
            Tuple of (total_count, chats)
        """
        # Get total count
        count_result = await db.execute(
            select(func.count(Chat.id)).where(
                or_(
                    Chat.participant_1_id == user_id,
                    Chat.participant_2_id == user_id,
                )
            )
        )
        total = count_result.scalar() or 0

        # Get chats ordered by last message
        result = await db.execute(
            select(Chat)
            .where(
                or_(
                    Chat.participant_1_id == user_id,
                    Chat.participant_2_id == user_id,
                )
            )
            .order_by(Chat.last_message_at.desc().nullsfirst())
            .limit(limit)
            .offset(offset)
        )
        chats = result.scalars().all()
        return total, chats

    @staticmethod
    async def add_reaction(
        message_id: UUID,
        user_id: UUID,
        emoji: str,
        db: AsyncSession,
    ) -> MessageReaction:
        """
        Add emoji reaction to message.

        Args:
            message_id: Message ID
            user_id: User ID
            emoji: Emoji character
            db: Database session

        Returns:
            MessageReaction

        Raises:
            HTTPException: If message not found
        """
        result = await db.execute(
            select(Message).where(Message.id == message_id)
        )
        message = result.scalar_one_or_none()

        if not message:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Message not found",
            )

        # Check if reaction already exists
        existing = await db.execute(
            select(MessageReaction).where(
                and_(
                    MessageReaction.message_id == message_id,
                    MessageReaction.user_id == user_id,
                    MessageReaction.emoji == emoji,
                )
            )
        )
        if existing.scalar_one_or_none():
            # Already reacted with this emoji, return it
            return existing.scalar_one()

        # Create new reaction
        reaction = MessageReaction(
            message_id=message_id,
            user_id=user_id,
            emoji=emoji,
        )
        db.add(reaction)
        await db.commit()
        await db.refresh(reaction)
        return reaction
