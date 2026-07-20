"""
Centralized Email Service using aiosmtplib + Mailtrap SMTP.
All email sending goes through this module using the credentials from .env.
"""
from __future__ import annotations

import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import aiosmtplib

from app.core.config import settings
from app.features.auth.email_templates import EmailTemplates, FriendEmailTemplates

logger = logging.getLogger(__name__)


class EmailService:
    """Async email sender backed by Mailtrap SMTP."""

    # ── Core send ─────────────────────────────────────────────────────────────

    @staticmethod
    async def send_email(
        to_email: str,
        subject: str,
        html_body: str,
    ) -> bool:
        """
        Send an HTML email via Mailtrap SMTP.

        Returns True on success, False on failure (errors are logged, not raised
        so that a failed email never breaks the calling API response).
        """
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = f"{settings.mail_from_name} <{settings.mail_from}>"
        msg["To"] = to_email
        msg.attach(MIMEText(html_body, "html"))

        try:
            await aiosmtplib.send(
                msg,
                hostname=settings.mail_server,
                port=settings.mail_port,
                username=settings.mail_username,
                password=settings.mail_password,
                start_tls=settings.mail_starttls,
                use_tls=settings.mail_ssl_tls,
            )
            logger.info("Email sent to=%s subject=%r", to_email, subject)
            return True
        except Exception as exc:
            logger.error("Failed to send email to=%s: %s", to_email, exc)
            return False

    # ── Welcome / Registration ────────────────────────────────────────────────

    @staticmethod
    async def send_welcome_email(
        to_email: str,
        username: str,
        verification_token: str,
    ) -> bool:
        """Send the welcome+verify email after registration."""
        verification_url = (
            f"{settings.frontend_url}/auth/verify-email/{verification_token}"
        )
        template = EmailTemplates.registration_email(username, verification_url)
        return await EmailService.send_email(to_email, template["subject"], template["html"])

    # ── Email Verification ────────────────────────────────────────────────────

    @staticmethod
    async def send_verify_email(
        to_email: str,
        username: str,
        verification_token: str,
    ) -> bool:
        """Send a standalone email-verification link (resend flow)."""
        verification_url = (
            f"{settings.frontend_url}/auth/verify-email/{verification_token}"
        )
        template = EmailTemplates.email_verification_reminder(username, verification_url)
        return await EmailService.send_email(to_email, template["subject"], template["html"])

    # ── Password Reset ────────────────────────────────────────────────────────

    @staticmethod
    async def send_password_reset_email(
        to_email: str,
        username: str,
        reset_token: str,
    ) -> bool:
        """Send the password-reset email containing the reset link."""
        reset_url = f"{settings.frontend_url}/auth/reset-password/{reset_token}"
        template = EmailTemplates.password_reset_email(username, reset_url)
        return await EmailService.send_email(to_email, template["subject"], template["html"])

    # ── Password Changed ──────────────────────────────────────────────────────

    @staticmethod
    async def send_password_changed_email(
        to_email: str,
        username: str,
    ) -> bool:
        """Notify the user that their password was successfully changed."""
        template = EmailTemplates.password_changed_email(username)
        return await EmailService.send_email(to_email, template["subject"], template["html"])

    # ── Friend Request ────────────────────────────────────────────────────────

    @staticmethod
    async def send_friend_request_email(
        to_email: str,
        sender_name: str,
        receiver_name: str,
    ) -> bool:
        """Notify a user that they received a friend request."""
        profile_url = f"{settings.frontend_url}/friends"
        template = FriendEmailTemplates.friend_request_email(
            sender_name, receiver_name, profile_url
        )
        return await EmailService.send_email(to_email, template["subject"], template["html"])

    # ── Friend Request Accepted ───────────────────────────────────────────────

    @staticmethod
    async def send_friend_request_accepted_email(
        to_email: str,
        accepter_name: str,
        requester_name: str,
    ) -> bool:
        """Notify the original requester that their friend request was accepted."""
        template = FriendEmailTemplates.friend_request_accepted_email(
            accepter_name, requester_name
        )
        return await EmailService.send_email(to_email, template["subject"], template["html"])
