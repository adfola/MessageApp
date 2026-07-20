"""
Auth Feature - Schemas
Pydantic models for API requests and responses
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field


# ── Request Schemas ───────────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    """User registration request."""

    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)
    confirm_password: str = Field(..., min_length=8, max_length=100)


class LoginRequest(BaseModel):
    """User login request."""

    username: str = Field(...)
    password: str = Field(...)
    remember_me: bool = False


class RefreshRequest(BaseModel):
    """Token refresh request."""

    refresh_token: str = Field(...)


class LogoutRequest(BaseModel):
    """Logout request."""

    refresh_token: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    """Change password request."""

    current_password: str = Field(...)
    new_password: str = Field(..., min_length=8, max_length=100)
    confirm_password: str = Field(..., min_length=8, max_length=100)


class RequestPasswordResetRequest(BaseModel):
    """Request password reset."""

    email: EmailStr


class ResetPasswordRequest(BaseModel):
    """Reset password with token."""

    token: str = Field(...)
    new_password: str = Field(..., min_length=8, max_length=100)
    confirm_password: str = Field(..., min_length=8, max_length=100)


class VerifyEmailRequest(BaseModel):
    """Verify email with token."""

    token: str = Field(...)


class ResendVerificationEmailRequest(BaseModel):
    """Request to resend verification email."""

    email: EmailStr


# ── Response Schemas ──────────────────────────────────────────────────────────

class TokenPair(BaseModel):
    """Access and refresh token pair."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserRead(BaseModel):
    """User profile response."""

    id: UUID
    username: str
    email: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool
    is_verified: bool
    is_online: bool
    created_at: datetime
    last_seen: Optional[datetime] = None

    class Config:
        from_attributes = True


class AuthResponse(BaseModel):
    """Complete authentication response."""

    user: UserRead
    tokens: TokenPair


class PasswordResetResponse(BaseModel):
    """Password reset confirmation."""

    message: str
    success: bool


class EmailVerificationResponse(BaseModel):
    """Email verification response."""

    message: str
    success: bool
