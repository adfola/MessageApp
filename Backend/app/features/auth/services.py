"""
Auth Feature - Services
Business logic for authentication
"""

from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from uuid import UUID, uuid4
import secrets

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.core.security import (
    get_password_hash,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
)
from app.features.auth.models import User, Session, PasswordResetToken


class AuthService:
    """Authentication service with business logic."""

    @staticmethod
    async def register_user(
        db: AsyncSession,
        username: str,
        email: str,
        password: str
    ) -> User:
        """
        Register a new user. Generates an email verification token.

        Returns:
            Created User object

        Raises:
            HTTPException: If username or email already exists
        """
        # Check if username or email already exists
        existing_user = await db.execute(
            select(User).where(
                (User.username == username) | (User.email == email)
            )
        )
        if existing_user.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username or email already exists",
            )

        # Generate email verification token
        verification_token = secrets.token_urlsafe(32)

        # Create user
        user = User(
            username=username,
            email=email,
            password_hash=get_password_hash(password),
            is_active=True,
            email_verification_token=verification_token,
        )

        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def authenticate_user(
        db: AsyncSession,
        username: str,
        password: str,
    ) -> User:
        """
        Authenticate user with username and password.

        Raises:
            HTTPException: If credentials are invalid
        """
        result = await db.execute(
            select(User).where(User.username == username)
        )
        user = result.scalar_one_or_none()

        if not user or not verify_password(password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )

        return user

    @staticmethod
    async def create_tokens(
        user_id: UUID,
        db: AsyncSession,
    ) -> Dict[str, str]:
        """
        Create access and refresh tokens for user.

        Returns:
            Dictionary with access_token, refresh_token, and token_type
        """
        access_token, _ = create_access_token(str(user_id))
        jti = str(uuid4())
        refresh_token_str = create_refresh_token(str(user_id), jti)

        # Store refresh token in database
        session = Session(
            user_id=user_id,
            refresh_token=refresh_token_str,
            expires_at=datetime.utcnow() + timedelta(days=7),
        )
        db.add(session)
        await db.commit()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token_str,
            "token_type": "bearer",
            "expires_in": 900,  # 15 minutes
        }

    @staticmethod
    async def refresh_access_token(
        refresh_token: str,
        db: AsyncSession,
    ) -> Dict[str, str]:
        """
        Refresh access token using refresh token.

        Raises:
            HTTPException: If refresh token is invalid or expired
        """
        try:
            payload = decode_token(refresh_token)
            user_id = UUID(payload["sub"])
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token",
            )

        # Verify token in database
        result = await db.execute(
            select(Session).where(
                (Session.refresh_token == refresh_token)
                & (Session.expires_at > datetime.utcnow())
            )
        )
        session = result.scalar_one_or_none()

        if not session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token expired or invalid",
            )

        # Create new access token (keep the same refresh token)
        access_token, _ = create_access_token(str(user_id))
        session.last_used_at = datetime.utcnow()
        await db.commit()

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
            "expires_in": 900,
        }

    @staticmethod
    async def logout(
        refresh_token: str,
        db: AsyncSession,
    ) -> None:
        """Logout user by invalidating refresh token."""
        result = await db.execute(
            select(Session).where(Session.refresh_token == refresh_token)
        )
        session = result.scalar_one_or_none()

        if session:
            await db.delete(session)
            await db.commit()

    @staticmethod
    async def change_password(
        user_id: UUID,
        current_password: str,
        new_password: str,
        db: AsyncSession,
    ) -> User:
        """
        Change user password. Returns the updated user object.

        Raises:
            HTTPException: If current password is incorrect
        """
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        user = result.scalar_one_or_none()

        if not user or not verify_password(current_password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Current password is incorrect",
            )

        user.password_hash = get_password_hash(new_password)
        user.last_password_change = datetime.utcnow()
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def request_password_reset(
        email: str,
        db: AsyncSession,
    ) -> Optional[Tuple[User, str]]:
        """
        Request password reset.

        Returns:
            Tuple of (User, reset_token) or None if user not found
        """
        result = await db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()

        if not user:
            # Don't reveal if email exists
            return None

        # Invalidate any existing reset tokens for this user
        existing_tokens = await db.execute(
            select(PasswordResetToken).where(
                (PasswordResetToken.user_id == user.id)
                & (PasswordResetToken.is_used == False)
            )
        )
        for old_token in existing_tokens.scalars().all():
            old_token.is_used = True

        # Create new password reset token
        token = secrets.token_urlsafe(32)
        reset_token = PasswordResetToken(
            user_id=user.id,
            token=token,
            expires_at=datetime.utcnow() + timedelta(hours=1),
        )
        db.add(reset_token)
        await db.commit()

        return user, token

    @staticmethod
    async def reset_password(
        token: str,
        new_password: str,
        db: AsyncSession,
    ) -> User:
        """
        Reset password with token.

        Raises:
            HTTPException: If token is invalid or expired
        """
        result = await db.execute(
            select(PasswordResetToken).where(
                (PasswordResetToken.token == token)
                & (PasswordResetToken.expires_at > datetime.utcnow())
                & (PasswordResetToken.is_used == False)
            )
        )
        reset_token = result.scalar_one_or_none()

        if not reset_token:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired password reset token",
            )

        # Update user password
        user_result = await db.execute(
            select(User).where(User.id == reset_token.user_id)
        )
        user = user_result.scalar_one()
        user.password_hash = get_password_hash(new_password)
        user.last_password_change = datetime.utcnow()

        # Mark token as used
        reset_token.is_used = True
        reset_token.used_at = datetime.utcnow()

        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def verify_email(
        token: str,
        db: AsyncSession,
    ) -> User:
        """
        Verify user email address using the verification token.

        Raises:
            HTTPException: If token is invalid or email is already verified
        """
        result = await db.execute(
            select(User).where(User.email_verification_token == token)
        )
        user = result.scalar_one_or_none()

        if not user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid or expired verification token",
            )

        if user.is_verified:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email is already verified",
            )

        user.is_verified = True
        user.email_verified_at = datetime.utcnow()
        user.email_verification_token = None  # Consume the token
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def resend_verification(
        email: str,
        db: AsyncSession,
    ) -> Optional[Tuple[User, str]]:
        """
        Generate a new email verification token for an unverified user.

        Returns:
            Tuple of (User, new_token) or None if user not found / already verified
        """
        result = await db.execute(
            select(User).where(User.email == email)
        )
        user = result.scalar_one_or_none()

        if not user or user.is_verified:
            # Don't reveal whether email exists or is already verified
            return None

        # Regenerate verification token
        new_token = secrets.token_urlsafe(32)
        user.email_verification_token = new_token
        await db.commit()
        await db.refresh(user)
        return user, new_token

    @staticmethod
    async def get_user_by_id(
        user_id: UUID,
        db: AsyncSession,
    ) -> Optional[User]:
        """Get user by ID."""
        result = await db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_user_by_email(
        email: str,
        db: AsyncSession,
    ) -> Optional[User]:
        """Get user by email."""
        result = await db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_user_by_username(
        username: str,
        db: AsyncSession,
    ) -> Optional[User]:
        """Get user by username."""
        result = await db.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()
