"""
Friends Feature - Routes
API endpoints for friend management
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user
from app.features.auth.models import User
from app.features.friends.schemas import (
    SendFriendRequestRequest,
    RespondFriendRequestRequest,
    BlockUserRequest,
    UnblockUserRequest,
    CancelFriendRequestRequest,
    SearchFriendsRequest,
    SendFriendRequestResponse,
    FriendRequestsResponse,
    FriendListResponse,
    BlockUserResponse,
    UserPreview,
    FriendRequestRead,
)
from app.features.friends.services import FriendsService
from app.features.friends.models import FriendRequestStatus
from app.features.notifications.models import NotificationType
from app.features.notifications.services import NotificationService
from app.websocket.manager import manager
from app.core.cache import cache_service, FRIENDS_LIST_TTL

router = APIRouter(prefix="/friends", tags=["friends"])


# ── Search Users ──────────────────────────────────────────────────────────────

@router.get("/search", status_code=status.HTTP_200_OK)
async def search_users_get(
    q: str,
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Search for users by username, email, or name (GET version).
    Returns friend status and pending request info per result.
    """
    total, users = await FriendsService.search_users(
        query=q,
        exclude_user_id=current_user.id,
        limit=limit,
        offset=offset,
        db=db,
    )
    return await _build_search_response(current_user.id, users, total, db)


@router.post("/search", status_code=status.HTTP_200_OK)
async def search_users_post(
    payload: SearchFriendsRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Search for users by username, email, or name (POST version — legacy).
    """
    total, users = await FriendsService.search_users(
        query=payload.query,
        exclude_user_id=current_user.id,
        limit=payload.limit,
        offset=payload.offset,
        db=db,
    )
    return await _build_search_response(current_user.id, users, total, db)


async def _build_search_response(current_user_id, users, total, db):
    items = []
    for user in users:
        is_friend = await FriendsService.are_friends(current_user_id, user.id, db)
        pending_req = await FriendsService.get_pending_request(current_user_id, user.id, db)
        items.append({
            **UserPreview.model_validate(user).model_dump(),
            "is_friend": is_friend,
            "has_pending_request": pending_req is not None,
            "friend_request_id": str(pending_req.id) if pending_req else None,
        })
    return {"total": total, "items": items}


# ── Send Friend Request ───────────────────────────────────────────────────────

@router.post("/request/send", response_model=SendFriendRequestResponse)
async def send_friend_request(
    payload: SendFriendRequestRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Send a friend request to another user.
    Creates a DB notification and pushes a WebSocket event to the recipient.
    """
    friend_request = await FriendsService.send_friend_request(
        sender_id=current_user.id,
        receiver_id=payload.receiver_id,
        message=payload.message,
        db=db,
    )

    # ── Persist notification ───────────────────────────────────────────────────
    sender_name = current_user.first_name or current_user.username
    await NotificationService.create_notification(
        recipient_id=payload.receiver_id,
        notification_type=NotificationType.FRIEND_REQUEST,
        title="New friend request",
        message=f"{sender_name} sent you a friend request",
        sender_id=current_user.id,
        related_user_id=current_user.id,
        db=db,
    )

    # ── Real-time push ─────────────────────────────────────────────────────────
    await manager.send_to_user(
        str(payload.receiver_id),
        "friend_request",
        {
            "request_id": str(friend_request.id),
            "sender": {
                "id": str(current_user.id),
                "username": current_user.username,
                "first_name": current_user.first_name,
                "last_name": current_user.last_name,
                "avatar_url": current_user.avatar_url,
            },
            "message": payload.message,
        },
    )

    # Invalidate cache
    await cache_service.invalidate_user_cache(str(current_user.id))
    await cache_service.invalidate_user_cache(str(payload.receiver_id))

    return SendFriendRequestResponse(
        message="Friend request sent",
        request_id=friend_request.id,
    )


# ── Get Pending Friend Requests ───────────────────────────────────────────────

@router.get("/requests/pending", response_model=FriendRequestsResponse)
async def get_pending_friend_requests(
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get pending friend requests for current user.
    """
    cache_key = f"user:pending_requests:{current_user.id}:{limit}:{offset}"
    cached = await cache_service.get(cache_key)
    if cached:
        return cached

    total, requests = await FriendsService.get_friend_requests(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
        db=db,
    )

    items = []
    for req in requests:
        sender = await FriendsService._get_user_by_id(req.sender_id, db)
        if sender:
            items.append(FriendRequestRead(
                id=req.id,
                sender=UserPreview.model_validate(sender),
                receiver_id=req.receiver_id,
                status=req.status.value,
                message=req.message,
                created_at=req.created_at,
                responded_at=req.responded_at,
            ))

    res_data = FriendRequestsResponse(
        pending_count=total,
        items=items,
    ).model_dump(mode="json")
    
    # Cache pending requests
    await cache_service.set(cache_key, res_data, 60)
    return res_data


# ── Accept Friend Request ─────────────────────────────────────────────────────

@router.post("/request/accept", status_code=status.HTTP_200_OK)
async def accept_friend_request(
    payload: RespondFriendRequestRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Accept a friend request.
    Notifies the original sender via WebSocket + DB notification.
    """
    # Fetch original sender_id from the request
    from app.features.friends.models import FriendRequest
    from sqlalchemy import select
    result = await db.execute(
        select(FriendRequest).where(FriendRequest.id == payload.request_id)
    )
    friend_req = result.scalar_one_or_none()

    if not payload.accept:
        await FriendsService.reject_friend_request(
            request_id=payload.request_id,
            receiver_id=current_user.id,
            db=db,
        )
        if friend_req:
            await cache_service.invalidate_user_cache(str(friend_req.sender_id))
        await cache_service.invalidate_user_cache(str(current_user.id))
        return {"message": "Friend request rejected"}

    friendship = await FriendsService.accept_friend_request(
        request_id=payload.request_id,
        receiver_id=current_user.id,
        db=db,
    )

    if friend_req:
        accepter_name = current_user.first_name or current_user.username

        # ── DB notification to the sender ──────────────────────────────────
        await NotificationService.create_notification(
            recipient_id=friend_req.sender_id,
            notification_type=NotificationType.FRIEND_REQUEST_ACCEPTED,
            title="Friend request accepted",
            message=f"{accepter_name} accepted your friend request",
            sender_id=current_user.id,
            related_user_id=current_user.id,
            db=db,
        )

        # ── Real-time WS push ──────────────────────────────────────────────
        await manager.send_to_user(
            str(friend_req.sender_id),
            "friend_request_accepted",
            {
                "accepter": {
                    "id": str(current_user.id),
                    "username": current_user.username,
                    "first_name": current_user.first_name,
                    "last_name": current_user.last_name,
                    "avatar_url": current_user.avatar_url,
                },
                "friendship_id": str(friendship.id) if friendship else None,
            },
        )
        await cache_service.invalidate_user_cache(str(friend_req.sender_id))

    await cache_service.invalidate_user_cache(str(current_user.id))
    return {"message": "Friend request accepted"}


# ── Reject Friend Request ─────────────────────────────────────────────────────

@router.post("/request/reject", status_code=status.HTTP_200_OK)
async def reject_friend_request(
    payload: RespondFriendRequestRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Reject a friend request.
    """
    from app.features.friends.models import FriendRequest
    from sqlalchemy import select
    result = await db.execute(
        select(FriendRequest).where(FriendRequest.id == payload.request_id)
    )
    friend_req = result.scalar_one_or_none()

    await FriendsService.reject_friend_request(
        request_id=payload.request_id,
        receiver_id=current_user.id,
        db=db,
    )

    if friend_req:
        await cache_service.invalidate_user_cache(str(friend_req.sender_id))
    await cache_service.invalidate_user_cache(str(current_user.id))

    return {"message": "Friend request rejected"}


# ── Get Friends List ──────────────────────────────────────────────────────────

@router.get("/list", response_model=FriendListResponse)
async def get_friends_list(
    limit: int = 20,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Get current user's friends list.
    """
    cache_key = f"user:friends:{current_user.id}:{limit}:{offset}"
    cached = await cache_service.get(cache_key)
    if cached:
        # Dynamically inject the is_online presence status from memory manager
        for item in cached.get("items", []):
            if "friend" in item:
                item["friend"]["is_online"] = manager.is_online(item["friend"]["id"])
        return cached

    total, friendships = await FriendsService.get_friends(
        user_id=current_user.id,
        limit=limit,
        offset=offset,
        db=db,
    )

    items = []
    for friendship in friendships:
        friend_id = (
            friendship.user_id_2
            if friendship.user_id_1 == current_user.id
            else friendship.user_id_1
        )
        friend = await FriendsService._get_user_by_id(friend_id, db)
        if friend:
            items.append({
                "id": friendship.id,
                "friend": {
                    **UserPreview.model_validate(friend).model_dump(),
                    "is_online": manager.is_online(str(friend.id)),
                },
                "created_at": friendship.created_at,
            })

    res_data = FriendListResponse(total=total, items=items).model_dump(mode="json")
    await cache_service.set(cache_key, res_data, FRIENDS_LIST_TTL)
    return res_data


# ── Remove Friend ─────────────────────────────────────────────────────────────

@router.post("/remove/{friend_id}", status_code=status.HTTP_200_OK)
async def remove_friend(
    friend_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Remove a friend.
    """
    from uuid import UUID
    friend_uuid = UUID(friend_id)

    await FriendsService.remove_friend(
        user_id=current_user.id,
        friend_id=friend_uuid,
        db=db,
    )

    await cache_service.invalidate_user_cache(str(current_user.id))
    await cache_service.invalidate_user_cache(str(friend_uuid))

    return {"message": "Friend removed"}


# ── Block User ────────────────────────────────────────────────────────────────

@router.post("/block", response_model=BlockUserResponse)
async def block_user(
    payload: BlockUserRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Block a user.
    """
    await FriendsService.block_user(
        blocker_id=current_user.id,
        blocked_id=payload.user_id,
        reason=payload.reason,
        db=db,
    )

    await cache_service.invalidate_user_cache(str(current_user.id))
    await cache_service.invalidate_user_cache(str(payload.user_id))

    return BlockUserResponse(
        message="User blocked successfully",
        success=True,
    )


# ── Cancel Friend Request ─────────────────────────────────────────────────────

@router.post("/request/cancel", status_code=status.HTTP_200_OK)
async def cancel_friend_request(
    payload: CancelFriendRequestRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Cancel a pending friend request.
    """
    from app.features.friends.models import FriendRequest
    from sqlalchemy import select
    result = await db.execute(
        select(FriendRequest).where(FriendRequest.id == payload.request_id)
    )
    friend_req = result.scalar_one_or_none()

    await FriendsService.cancel_friend_request(
        request_id=payload.request_id,
        sender_id=current_user.id,
        db=db,
    )

    if friend_req:
        await cache_service.invalidate_user_cache(str(friend_req.receiver_id))
    await cache_service.invalidate_user_cache(str(current_user.id))

    return {"message": "Friend request cancelled"}


# ── Unblock User ──────────────────────────────────────────────────────────────

@router.post("/unblock", status_code=status.HTTP_200_OK)
async def unblock_user(
    payload: UnblockUserRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Unblock a blocked user.
    """
    await FriendsService.unblock_user(
        blocker_id=current_user.id,
        blocked_id=payload.user_id,
        db=db,
    )

    await cache_service.invalidate_user_cache(str(current_user.id))
    await cache_service.invalidate_user_cache(str(payload.user_id))

    return {"message": "User unblocked successfully"}

