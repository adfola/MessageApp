"""
Auth Feature - Routes
API endpoints for authentication
"""

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.api.deps import get_current_user
from app.db.redis import get_redis
from app.core.security import decode_token_unverified
from app.dependencies.deps import blacklist_key
from app.features.auth.models import User
from app.features.auth.schemas import (
    RegisterRequest,
    LoginRequest,
    RefreshRequest,
    LogoutRequest,
    ChangePasswordRequest,
    RequestPasswordResetRequest,
    ResetPasswordRequest,
    VerifyEmailRequest,
    ResendVerificationEmailRequest,
    AuthResponse,
    TokenPair,
    UserRead,
    PasswordResetResponse,
    EmailVerificationResponse,
)
from app.features.auth.services import AuthService
from app.services.email_service import EmailService

router = APIRouter(prefix="/auth", tags=["auth"])


# ── Register ──────────────────────────────────────────────────────────────────

@router.post(
    "/register",
    response_model=AuthResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register(
    payload: RegisterRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Register a new user account.
    """
    if payload.password != payload.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match",
        )

    user = await AuthService.register_user(
        db=db,
        username=payload.username,
        email=payload.email,
        password=payload.password,
    )

    tokens = await AuthService.create_tokens(user.id, db)

    # Fire-and-forget: send welcome email in the background so the
    # response returns immediately (avoids 10 s SMTP timeout issues).
    if user.email_verification_token:
        background_tasks.add_task(
            EmailService.send_welcome_email,
            user.email,
            user.username,
            user.email_verification_token,
        )

    return AuthResponse(
        user=UserRead.model_validate(user),
        tokens=TokenPair(**tokens),
    )


# ── Login ─────────────────────────────────────────────────────────────────────

@router.post("/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Authenticate user and return tokens.
    """
    user = await AuthService.authenticate_user(
        db=db,
        username=payload.username,
        password=payload.password,
    )

    tokens = await AuthService.create_tokens(user.id, db)

    return AuthResponse(
        user=UserRead.model_validate(user),
        tokens=TokenPair(**tokens),
    )


# ── Refresh Token ─────────────────────────────────────────────────────────────

@router.post("/refresh", response_model=TokenPair)
async def refresh_token(
    payload: RefreshRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Refresh access token.
    """
    tokens = await AuthService.refresh_access_token(
        refresh_token=payload.refresh_token,
        db=db,
    )
    return TokenPair(**tokens)


# ── Logout ────────────────────────────────────────────────────────────────────

@router.post("/logout", status_code=status.HTTP_200_OK)
async def logout(
    payload: LogoutRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
    redis = Depends(get_redis),
):
    """
    Logout user.
    """
    if payload.refresh_token:
        await AuthService.logout(
            refresh_token=payload.refresh_token,
            db=db,
        )

    auth_header = request.headers.get("Authorization")
    if auth_header and auth_header.startswith("Bearer "):
        token = auth_header.split(" ")[1]
        payload_jwt = decode_token_unverified(token)
        if payload_jwt:
            jti = payload_jwt.get("jti")
            exp = payload_jwt.get("exp")
            if jti and exp:
                from datetime import datetime, timezone
                now = datetime.now(timezone.utc).timestamp()
                ttl = int(exp - now)
                if ttl > 0:
                    try:
                        await redis.set(blacklist_key(jti), "true", ex=ttl)
                    except Exception:
                        pass

    return {"message": "Logout successful"}


# ── Change Password ───────────────────────────────────────────────────────────

@router.post("/change-password", status_code=status.HTTP_200_OK)
async def change_password(
    payload: ChangePasswordRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Change user password.
    """
    if payload.new_password != payload.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match",
        )

    updated_user = await AuthService.change_password(
        user_id=current_user.id,
        current_password=payload.current_password,
        new_password=payload.new_password,
        db=db,
    )

    # Send notification email in the background
    background_tasks.add_task(
        EmailService.send_password_changed_email,
        updated_user.email,
        updated_user.username,
    )

    return {"message": "Password changed successfully"}


# ── Request Password Reset ────────────────────────────────────────────────────

@router.post("/password-reset/request", status_code=status.HTTP_200_OK)
async def request_password_reset(
    payload: RequestPasswordResetRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Request password reset. Sends email with reset link.
    """
    result = await AuthService.request_password_reset(
        email=payload.email,
        db=db,
    )

    if result:
        user, token = result
        background_tasks.add_task(
            EmailService.send_password_reset_email,
            user.email,
            user.username,
            token,
        )

    return {"message": "If email exists, password reset instructions have been sent"}


# ── Reset Password ────────────────────────────────────────────────────────────

@router.post("/password-reset/confirm", response_model=PasswordResetResponse)
async def reset_password(
    payload: ResetPasswordRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Reset password with reset token.
    """
    if payload.new_password != payload.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match",
        )

    user = await AuthService.reset_password(
        token=payload.token,
        new_password=payload.new_password,
        db=db,
    )

    background_tasks.add_task(
        EmailService.send_password_changed_email,
        user.email,
        user.username,
    )

    return PasswordResetResponse(
        message="Password reset successfully",
        success=True,
    )


# ── Verify Email ──────────────────────────────────────────────────────────────

@router.post("/email/verify", response_model=EmailVerificationResponse)
async def verify_email(
    payload: VerifyEmailRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Verify user email with verification token.
    """
    await AuthService.verify_email(payload.token, db)
    return EmailVerificationResponse(
        message="Email verified successfully",
        success=True,
    )


# ── Resend Verification Email ────────────────────────────────────────────────

@router.post("/email/resend-verification", status_code=status.HTTP_200_OK)
async def resend_verification_email(
    payload: ResendVerificationEmailRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Resend verification email to user.
    """
    result = await AuthService.resend_verification(payload.email, db)

    if result:
        user, new_token = result
        background_tasks.add_task(
            EmailService.send_verify_email,
            user.email,
            user.username,
            new_token,
        )

    return {"message": "If email exists and unverified, verification email has been sent"}


# ── Get Current User Profile ──────────────────────────────────────────────────

@router.get("/me", response_model=UserRead)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
):
    """
    Get current authenticated user's profile.
    """
    return UserRead.model_validate(current_user)
