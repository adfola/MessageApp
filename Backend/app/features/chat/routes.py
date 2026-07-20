"""
Chat Feature - Routes
API endpoints for chat functionality
"""

from fastapi import APIRouter, Depends, status, File, UploadFile, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import asyncio
import cloudinary.uploader
from app.core.config import settings

from app.db.session import get_db
from app.api.deps import get_current_user
from app.features.auth.models import User
from app.features.chat.schemas import (
    SendMessageRequest,
    EditMessageRequest,
    DeleteMessageRequest,
    MarkMessageReadRequest,
    AddReactionRequest,
    ClearChatRequest,
    ArchiveChatRequest,
    BlockUserRequest,
    MessagesListResponse,
    ChatsListResponse,
    SendMessageResponse,
    MessageDeletedResponse,
    MessageRead,
    ChatWithLastMessageRead,
)
from app.features.chat.services import ChatService
from app.schemas.user import UserPublic
from app.websocket.manager import manager
from app.core.cache import cache_service, CHAT_LIST_TTL

router = APIRouter(prefix="/chats", tags=["chat"])


# ── Create Direct Chat ────────────────────────────────────────────────────────

@router.post("/create/{recipient_id}", response_model=ChatWithLastMessageRead)
async def create_direct_chat(
    recipient_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new direct chat conversation or get existing one.
    """
    from uuid import UUID
    recipient_uuid = UUID(recipient_id)

    chat = await ChatService.get_or_create_chat(
        user_id_1=current_user.id,
        user_id_2=recipient_uuid,
        db=db,
    )

    from app.services import user_service
    p1 = await user_service.get_user_by_id(db, chat.participant_1_id)
    p2 = await user_service.get_user_by_id(db, chat.participant_2_id)
    participants = []
    if p1:
        participants.append(UserPublic.model_validate(p1))
    if p2:
        participants.append(UserPublic.model_validate(p2))

    # Invalidate caches
    await cache_service.invalidate_user_cache(str(current_user.id))
    await cache_service.invalidate_user_cache(str(recipient_uuid))

    return ChatWithLastMessageRead(
        id=chat.id,
        participant_1_id=chat.participant_1_id,
        participant_2_id=chat.participant_2_id,
        participants=participants,
        last_message=None,
        unread_count=0,
        created_at=chat.created_at,
        last_message_at=chat.last_message_at,
    )

# ── Upload Attachment ─────────────────────────────────────────────────────────

@router.post("/upload", status_code=status.HTTP_200_OK)
async def upload_chat_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    """
    Upload a file or image for chat attachments.
    """
    content = await file.read()
    max_bytes = 10 * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File too large. Max size is 10MB",
        )

    content_type = file.content_type or ""
    file_type = "image" if content_type.startswith("image/") else "file"

    try:
        upload_result = await asyncio.to_thread(
            cloudinary.uploader.upload,
            content,
            folder="messageapp/attachments",
            resource_type="auto",
        )
        secure_url = upload_result.get("secure_url")
    except Exception:
        import os
        import uuid
        filename = f"{uuid.uuid4()}_{file.filename}"
        local_dir = os.path.join("uploads", "attachments")
        os.makedirs(local_dir, exist_ok=True)
        local_path = os.path.join(local_dir, filename)
        with open(local_path, "wb") as f:
            f.write(content)
        secure_url = f"/uploads/attachments/{filename}"

    return {
        "url": secure_url,
        "type": file_type,
        "filename": file.filename,
    }


# ── Send Message ──────────────────────────────────────────────────────────────


@router.post("/message/send", response_model=SendMessageResponse)
async def send_message(
    payload: SendMessageRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Send a message to a friend.
    The message is persisted and then pushed to the recipient over WebSocket.
    """
    message = await ChatService.send_message(
        sender_id=current_user.id,
        recipient_id=payload.recipient_id,
        content=payload.content,
        attachment_url=payload.attachment_url,
        attachment_type=payload.attachment_type,
        db=db,
    )

    # Push new_message event to the recipient in real-time
    message_data = MessageRead.model_validate(message).model_dump(mode="json")
    await manager.send_to_user(
        str(payload.recipient_id),
        "new_message",
        message_data,
    )
    # Also echo back to the sender's other open tabs
    await manager.send_to_user(
        str(current_user.id),
        "new_message",
        message_data,
    )

    # Invalidate caches
    await cache_service.invalidate_user_cache(str(current_user.id))
    await cache_service.invalidate_user_cache(str(payload.recipient_id))

    return SendMessageResponse(message=MessageRead.model_validate(message))


# ── Get Messages ──────────────────────────────────────────────────────────────

@router.get("/messages/{chat_id}", response_model=MessagesListResponse)
async def get_messages(
    chat_id: str,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get messages from a chat (paginated, newest last).
    """
    from uuid import UUID
    chat_uuid = UUID(chat_id)

    total, messages = await ChatService.get_messages(
        chat_id=chat_uuid,
        user_id=current_user.id,
        limit=limit,
        offset=offset,
        db=db,
    )

    return MessagesListResponse(
        total=total,
        items=[MessageRead.model_validate(m) for m in messages],
    )


# ── Mark Message as Read ──────────────────────────────────────────────────────

@router.post("/message/read", status_code=status.HTTP_200_OK)
async def mark_message_read(
    payload: MarkMessageReadRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Mark a message as read. Sends a read_receipt event to the original sender.
    """
    message = await ChatService.mark_message_read(
        message_id=payload.message_id,
        user_id=current_user.id,
        db=db,
    )

    # Notify the sender that the message was read
    await manager.send_to_user(
        str(message.sender_id),
        "read_receipt",
        {
            "message_id": str(message.id),
            "chat_id": str(message.chat_id),
            "read_by": str(current_user.id),
            "read_at": message.read_at.isoformat() if message.read_at else None,
        },
    )

    await cache_service.invalidate_user_cache(str(current_user.id))
    await cache_service.invalidate_user_cache(str(message.sender_id))

    return {"message": "Message marked as read"}


# ── Edit Message ──────────────────────────────────────────────────────────────

@router.put("/message/edit", response_model=SendMessageResponse)
async def edit_message(
    payload: EditMessageRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Edit a message (only your own messages). Broadcasts message_edited to both participants.
    """
    message = await ChatService.edit_message(
        message_id=payload.message_id,
        user_id=current_user.id,
        new_content=payload.content,
        db=db,
    )

    # Fetch chat to know the other participant
    from app.features.chat.models import Chat
    from sqlalchemy import select
    result = await db.execute(select(Chat).where(Chat.id == message.chat_id))
    chat = result.scalar_one_or_none()
    if chat:
        message_data = MessageRead.model_validate(message).model_dump(mode="json")
        await manager.broadcast_to_chat(
            [str(chat.participant_1_id), str(chat.participant_2_id)],
            "message_edited",
            message_data,
        )
        await cache_service.invalidate_user_cache(str(chat.participant_1_id))
        await cache_service.invalidate_user_cache(str(chat.participant_2_id))

    return SendMessageResponse(message=MessageRead.model_validate(message))


# ── Delete Message ────────────────────────────────────────────────────────────

@router.delete("/message/delete", response_model=MessageDeletedResponse)
async def delete_message(
    payload: DeleteMessageRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete a message (only your own messages). Broadcasts message_deleted to both participants.
    """
    # Fetch chat info before deleting
    from app.features.chat.models import Chat, Message
    from sqlalchemy import select
    msg_result = await db.execute(
        select(Message).where(Message.id == payload.message_id)
    )
    msg = msg_result.scalar_one_or_none()
    chat_id = str(msg.chat_id) if msg else None

    chat = None
    if chat_id:
        chat_result = await db.execute(select(Chat).where(Chat.id == msg.chat_id))
        chat = chat_result.scalar_one_or_none()

    await ChatService.delete_message(
        message_id=payload.message_id,
        user_id=current_user.id,
        db=db,
    )

    if chat:
        await manager.broadcast_to_chat(
            [str(chat.participant_1_id), str(chat.participant_2_id)],
            "message_deleted",
            {"message_id": str(payload.message_id), "chat_id": chat_id},
        )
        await cache_service.invalidate_user_cache(str(chat.participant_1_id))
        await cache_service.invalidate_user_cache(str(chat.participant_2_id))

    return MessageDeletedResponse(
        message="Message deleted successfully",
        success=True,
    )


# ── Get All Chats ────────────────────────────────────────────────────────────

@router.get("/list", response_model=ChatsListResponse)
async def get_chats(
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get all chats for current user, ordered by most recent message.
    """
    cache_key = f"user:chats:{current_user.id}:{limit}:{offset}"
    cached = await cache_service.get(cache_key)
    if cached:
        return cached

    from app.features.chat.models import Message
    from sqlalchemy import select

    total, chats = await ChatService.get_user_chats(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
        db=db,
    )

    items = []
    from app.services import user_service
    for chat in chats:
        # Fetch last message
        last_msg_result = await db.execute(
            select(Message)
            .where(Message.chat_id == chat.id)
            .order_by(Message.created_at.desc())
            .limit(1)
        )
        last_msg = last_msg_result.scalar_one_or_none()

        # Count unread messages for this user
        from sqlalchemy import func, and_
        unread_result = await db.execute(
            select(func.count(Message.id)).where(
                and_(
                    Message.chat_id == chat.id,
                    Message.is_read == False,
                    Message.sender_id != current_user.id,
                )
            )
        )
        unread_count = unread_result.scalar() or 0

        # Fetch participants
        p1 = await user_service.get_user_by_id(db, chat.participant_1_id)
        p2 = await user_service.get_user_by_id(db, chat.participant_2_id)
        participants = []
        if p1:
            participants.append(UserPublic.model_validate(p1))
        if p2:
            participants.append(UserPublic.model_validate(p2))

        items.append(ChatWithLastMessageRead(
            id=chat.id,
            participant_1_id=chat.participant_1_id,
            participant_2_id=chat.participant_2_id,
            participants=participants,
            last_message=MessageRead.model_validate(last_msg) if last_msg else None,
            unread_count=unread_count,
            created_at=chat.created_at,
            last_message_at=chat.last_message_at,
        ))

    res_data = ChatsListResponse(total=total, items=items).model_dump(mode="json")
    await cache_service.set(cache_key, res_data, CHAT_LIST_TTL)
    return res_data


# ── Add Reaction ──────────────────────────────────────────────────────────────

@router.post("/message/react", status_code=status.HTTP_200_OK)
async def add_reaction(
    payload: AddReactionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Add emoji reaction to a message.
    """
    reaction = await ChatService.add_reaction(
        message_id=payload.message_id,
        user_id=current_user.id,
        emoji=payload.emoji,
        db=db,
    )

    # Real-time WebSocket broadcast of reaction
    from app.features.chat.models import Chat, Message
    from sqlalchemy import select
    msg_result = await db.execute(
        select(Message).where(Message.id == payload.message_id)
    )
    msg = msg_result.scalar_one_or_none()
    if msg:
        chat_result = await db.execute(
            select(Chat).where(Chat.id == msg.chat_id)
        )
        chat = chat_result.scalar_one_or_none()
        if chat:
            await manager.broadcast_to_chat(
                [str(chat.participant_1_id), str(chat.participant_2_id)],
                "message_reaction",
                {
                    "message_id": str(payload.message_id),
                    "chat_id": str(chat.id),
                    "user_id": str(current_user.id),
                    "emoji": payload.emoji,
                }
            )

    return {"message": "Reaction added", "reaction_id": str(reaction.id)}


# ── Clear Chat ────────────────────────────────────────────────────────────────

@router.delete("/clear/{chat_id}", status_code=status.HTTP_200_OK)
async def clear_chat(
    chat_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete ALL messages in a chat for both participants.
    Only a participant of the chat can clear it.
    """
    from uuid import UUID
    from sqlalchemy import select, delete
    from app.features.chat.models import Chat, Message

    chat_uuid = UUID(chat_id)
    result = await db.execute(select(Chat).where(Chat.id == chat_uuid))
    chat = result.scalar_one_or_none()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    if current_user.id not in (chat.participant_1_id, chat.participant_2_id):
        raise HTTPException(status_code=403, detail="Not a participant")

    await db.execute(delete(Message).where(Message.chat_id == chat_uuid))
    chat.last_message_at = None
    await db.commit()

    # Notify both participants via WebSocket
    await manager.broadcast_to_chat(
        [str(chat.participant_1_id), str(chat.participant_2_id)],
        "chat_cleared",
        {"chat_id": str(chat_uuid), "cleared_by": str(current_user.id)}
    )
    await cache_service.delete(f"chat_list:{chat.participant_1_id}")
    await cache_service.delete(f"chat_list:{chat.participant_2_id}")

    return {"message": "Chat cleared", "chat_id": chat_id}


# ── Archive Chat ──────────────────────────────────────────────────────────────

@router.post("/archive", status_code=status.HTTP_200_OK)
async def archive_chat(
    payload: ArchiveChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Archive or unarchive a chat for the current user.
    """
    from sqlalchemy import select
    from app.features.chat.models import Chat

    result = await db.execute(select(Chat).where(Chat.id == payload.chat_id))
    chat = result.scalar_one_or_none()
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    if current_user.id not in (chat.participant_1_id, chat.participant_2_id):
        raise HTTPException(status_code=403, detail="Not a participant")

    if current_user.id == chat.participant_1_id:
        chat.is_archived_by_1 = payload.archived
    else:
        chat.is_archived_by_2 = payload.archived
    await db.commit()

    await cache_service.delete(f"chat_list:{current_user.id}")
    return {"message": "Chat archived" if payload.archived else "Chat unarchived", "chat_id": str(payload.chat_id)}


# ── Block User ────────────────────────────────────────────────────────────────

@router.post("/block", status_code=status.HTTP_200_OK)
async def block_user(
    payload: BlockUserRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Block or unblock a user.
    """
    from sqlalchemy import select, delete as sql_delete
    from app.features.chat.models import BlockedUser
    import uuid

    if payload.blocked:
        # Check if already blocked
        existing = await db.execute(
            select(BlockedUser).where(
                BlockedUser.blocker_id == current_user.id,
                BlockedUser.blocked_id == payload.user_id,
            )
        )
        if not existing.scalar_one_or_none():
            block = BlockedUser(
                id=uuid.uuid4(),
                blocker_id=current_user.id,
                blocked_id=payload.user_id,
            )
            db.add(block)
            await db.commit()
        return {"message": "User blocked", "user_id": str(payload.user_id)}
    else:
        await db.execute(
            sql_delete(BlockedUser).where(
                BlockedUser.blocker_id == current_user.id,
                BlockedUser.blocked_id == payload.user_id,
            )
        )
        await db.commit()
        return {"message": "User unblocked", "user_id": str(payload.user_id)}
