"""
Friends Feature - Services
Business logic for friend management
"""

from datetime import datetime
from typing import List, Tuple, Optional
from uuid import UUID

from sqlalchemy import select, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.features.auth.models import User
from app.features.friends.models import (
    FriendRequest,
    Friendship,
    BlockedUser,
    FriendRequestStatus,
)


class FriendsService:
    """Friends service with business logic."""

    @staticmethod
    async def send_friend_request(
        sender_id: UUID,
        receiver_id: UUID,
        message: Optional[str],
        db: AsyncSession,
    ) -> FriendRequest:
        """
        Send a friend request.

        Args:
            sender_id: Sender user ID
            receiver_id: Receiver user ID
            message: Optional message
            db: Database session

        Returns:
            Created FriendRequest

        Raises:
            HTTPException: If request cannot be sent
        """
        # Check if users are the same
        if sender_id == receiver_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot send friend request to yourself",
            )

        # Check if already friends
        is_friend = await FriendsService.are_friends(sender_id, receiver_id, db)
        if is_friend:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Users are already friends",
            )

        # Check if request already exists
        result = await db.execute(
            select(FriendRequest).where(
                and_(
                    FriendRequest.sender_id == sender_id,
                    FriendRequest.receiver_id == receiver_id,
                    FriendRequest.status == FriendRequestStatus.PENDING,
                )
            )
        )
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Friend request already sent",
            )

        # Check if blocked
        is_blocked = await FriendsService.is_user_blocked(
            sender_id, receiver_id, db
        )
        if is_blocked:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot send friend request to this user",
            )

        # Create friend request
        friend_request = FriendRequest(
            sender_id=sender_id,
            receiver_id=receiver_id,
            message=message,
            status=FriendRequestStatus.PENDING,
        )
        db.add(friend_request)
        await db.commit()
        await db.refresh(friend_request)
        return friend_request

    @staticmethod
    async def accept_friend_request(
        request_id: UUID,
        receiver_id: UUID,
        db: AsyncSession,
    ) -> Friendship:
        """
        Accept a friend request.

        Args:
            request_id: Friend request ID
            receiver_id: Receiver user ID (must match the receiver)
            db: Database session

        Returns:
            Created Friendship

        Raises:
            HTTPException: If request is invalid
        """
        result = await db.execute(
            select(FriendRequest).where(FriendRequest.id == request_id)
        )
        friend_request = result.scalar_one_or_none()

        if not friend_request:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Friend request not found",
            )

        if friend_request.receiver_id != receiver_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to accept this request",
            )

        if friend_request.status != FriendRequestStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Request is already {friend_request.status}",
            )

        # Create friendship (store with min_id, max_id order)
        user_id_1 = min(friend_request.sender_id, friend_request.receiver_id)
        user_id_2 = max(friend_request.sender_id, friend_request.receiver_id)

        friendship = Friendship(user_id_1=user_id_1, user_id_2=user_id_2)
        db.add(friendship)

        # Update friend request
        friend_request.status = FriendRequestStatus.ACCEPTED
        friend_request.responded_at = datetime.utcnow()

        await db.commit()
        await db.refresh(friendship)
        return friendship

    @staticmethod
    async def reject_friend_request(
        request_id: UUID,
        receiver_id: UUID,
        db: AsyncSession,
    ) -> None:
        """
        Reject a friend request.

        Args:
            request_id: Friend request ID
            receiver_id: Receiver user ID
            db: Database session

        Raises:
            HTTPException: If request is invalid
        """
        result = await db.execute(
            select(FriendRequest).where(FriendRequest.id == request_id)
        )
        friend_request = result.scalar_one_or_none()

        if not friend_request:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Friend request not found",
            )

        if friend_request.receiver_id != receiver_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to reject this request",
            )

        if friend_request.status != FriendRequestStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Request is already {friend_request.status}",
            )

        friend_request.status = FriendRequestStatus.REJECTED
        friend_request.responded_at = datetime.utcnow()
        await db.commit()

    @staticmethod
    async def get_friend_requests(
        user_id: UUID,
        limit: int,
        offset: int,
        db: AsyncSession,
    ) -> Tuple[int, List[FriendRequest]]:
        """
        Get pending friend requests for user.

        Args:
            user_id: User ID
            limit: Result limit
            offset: Result offset
            db: Database session

        Returns:
            Tuple of (total_count, requests)
        """
        # Get total count
        count_result = await db.execute(
            select(func.count(FriendRequest.id)).where(
                and_(
                    FriendRequest.receiver_id == user_id,
                    FriendRequest.status == FriendRequestStatus.PENDING,
                )
            )
        )
        total = count_result.scalar() or 0

        # Get requests
        result = await db.execute(
            select(FriendRequest)
            .where(
                and_(
                    FriendRequest.receiver_id == user_id,
                    FriendRequest.status == FriendRequestStatus.PENDING,
                )
            )
            .order_by(FriendRequest.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        requests = result.scalars().all()
        return total, requests

    @staticmethod
    async def get_friends(
        user_id: UUID,
        limit: int,
        offset: int,
        db: AsyncSession,
    ) -> Tuple[int, List[Friendship]]:
        """
        Get user's friends.

        Args:
            user_id: User ID
            limit: Result limit
            offset: Result offset
            db: Database session

        Returns:
            Tuple of (total_count, friendships)
        """
        # Get total count
        count_result = await db.execute(
            select(func.count(Friendship.id)).where(
                or_(
                    Friendship.user_id_1 == user_id,
                    Friendship.user_id_2 == user_id,
                )
            )
        )
        total = count_result.scalar() or 0

        # Get friendships
        result = await db.execute(
            select(Friendship)
            .where(
                or_(
                    Friendship.user_id_1 == user_id,
                    Friendship.user_id_2 == user_id,
                )
            )
            .order_by(Friendship.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        friendships = result.scalars().all()
        return total, friendships

    @staticmethod
    async def are_friends(
        user_id_1: UUID,
        user_id_2: UUID,
        db: AsyncSession,
    ) -> bool:
        """Check if two users are friends."""
        min_id = min(user_id_1, user_id_2)
        max_id = max(user_id_1, user_id_2)

        result = await db.execute(
            select(Friendship).where(
                and_(
                    Friendship.user_id_1 == min_id,
                    Friendship.user_id_2 == max_id,
                )
            )
        )
        return result.scalar_one_or_none() is not None

    @staticmethod
    async def remove_friend(
        user_id: UUID,
        friend_id: UUID,
        db: AsyncSession,
    ) -> None:
        """Remove a friend."""
        min_id = min(user_id, friend_id)
        max_id = max(user_id, friend_id)

        result = await db.execute(
            select(Friendship).where(
                and_(
                    Friendship.user_id_1 == min_id,
                    Friendship.user_id_2 == max_id,
                )
            )
        )
        friendship = result.scalar_one_or_none()

        if friendship:
            await db.delete(friendship)
            await db.commit()

    @staticmethod
    async def block_user(
        blocker_id: UUID,
        blocked_id: UUID,
        reason: Optional[str],
        db: AsyncSession,
    ) -> BlockedUser:
        """Block a user."""
        if blocker_id == blocked_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot block yourself",
            )

        blocked_user = BlockedUser(
            blocker_id=blocker_id,
            blocked_id=blocked_id,
            reason=reason,
        )
        db.add(blocked_user)

        # Remove friendship if exists
        await FriendsService.remove_friend(blocker_id, blocked_id, db)

        await db.commit()
        return blocked_user

    @staticmethod
    async def is_user_blocked(
        blocker_id: UUID,
        blocked_id: UUID,
        db: AsyncSession,
    ) -> bool:
        """Check if user is blocked."""
        result = await db.execute(
            select(BlockedUser).where(
                and_(
                    BlockedUser.blocker_id == blocker_id,
                    BlockedUser.blocked_id == blocked_id,
                )
            )
        )
        return result.scalar_one_or_none() is not None

    @staticmethod
    async def search_users(
        query: str,
        exclude_user_id: UUID,
        limit: int,
        offset: int,
        db: AsyncSession,
    ) -> Tuple[int, List[User]]:
        """
        Search for users by username or email.

        Args:
            query: Search query
            exclude_user_id: User ID to exclude (usually current user)
            limit: Result limit
            offset: Result offset
            db: Database session

        Returns:
            Tuple of (total_count, users)
        """
        search_term = f"%{query}%"

        # Get total count
        count_result = await db.execute(
            select(func.count(User.id)).where(
                and_(
                    User.id != exclude_user_id,
                    User.is_active == True,
                    or_(
                        User.username.ilike(search_term),
                        User.email.ilike(search_term),
                        User.first_name.ilike(search_term),
                        User.last_name.ilike(search_term),
                    ),
                )
            )
        )
        total = count_result.scalar() or 0

        # Get users
        result = await db.execute(
            select(User)
            .where(
                and_(
                    User.id != exclude_user_id,
                    User.is_active == True,
                    or_(
                        User.username.ilike(search_term),
                        User.email.ilike(search_term),
                        User.first_name.ilike(search_term),
                        User.last_name.ilike(search_term),
                    ),
                )
            )
            .order_by(User.username)
            .limit(limit)
            .offset(offset)
        )
        users = result.scalars().all()
        return total, users

    @staticmethod
    async def _get_user_by_id(user_id: UUID, db: AsyncSession) -> Optional[User]:
        """Helper to get user by ID."""
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_pending_request(sender_id: UUID, receiver_id: UUID, db: AsyncSession) -> Optional[FriendRequest]:
        """Check if there is a pending friend request between two users (either way)."""
        result = await db.execute(
            select(FriendRequest).where(
                and_(
                    FriendRequest.status == FriendRequestStatus.PENDING,
                    or_(
                        and_(FriendRequest.sender_id == sender_id, FriendRequest.receiver_id == receiver_id),
                        and_(FriendRequest.sender_id == receiver_id, FriendRequest.receiver_id == sender_id)
                    )
                )
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def cancel_friend_request(request_id: UUID, sender_id: UUID, db: AsyncSession) -> None:
        """Cancel a pending friend request (only the sender can do this)."""
        result = await db.execute(
            select(FriendRequest).where(FriendRequest.id == request_id)
        )
        friend_request = result.scalar_one_or_none()
        if not friend_request:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Friend request not found",
            )
        if friend_request.sender_id != sender_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to cancel this request",
            )
        if friend_request.status != FriendRequestStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Request is already {friend_request.status.value}",
            )
        await db.delete(friend_request)
        await db.commit()

    @staticmethod
    async def unblock_user(blocker_id: UUID, blocked_id: UUID, db: AsyncSession) -> None:
        """Unblock a blocked user."""
        result = await db.execute(
            select(BlockedUser).where(
                and_(
                    BlockedUser.blocker_id == blocker_id,
                    BlockedUser.blocked_id == blocked_id
                )
            )
        )
        blocked_user = result.scalar_one_or_none()
        if blocked_user:
            await db.delete(blocked_user)
            await db.commit()

