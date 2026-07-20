"""
Auth Feature - Email Templates
HTML email templates for Mailtrap
"""

from typing import Dict, Any


class EmailTemplates:
    """Email templates for authentication emails."""

    @staticmethod
    def registration_email(user_name: str, verification_url: str) -> Dict[str, str]:
        """
        Email template for new user registration.

        Args:
            user_name: User's display name
            verification_url: URL to verify email

        Returns:
            Dictionary with subject and HTML body
        """
        html_body = f"""
        <html>
            <head>
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                        background-color: #f5f5f5;
                        color: #333;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        padding: 20px;
                        background-color: white;
                        border-radius: 8px;
                        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                    }}
                    .header {{
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 30px;
                        border-radius: 8px 8px 0 0;
                        text-align: center;
                    }}
                    .header h1 {{
                        margin: 0;
                        font-size: 24px;
                    }}
                    .content {{
                        padding: 30px;
                    }}
                    .button {{
                        display: inline-block;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 12px 30px;
                        border-radius: 6px;
                        text-decoration: none;
                        font-weight: 600;
                        margin: 20px 0;
                    }}
                    .button:hover {{
                        opacity: 0.9;
                    }}
                    .footer {{
                        border-top: 1px solid #eee;
                        padding-top: 20px;
                        font-size: 12px;
                        color: #666;
                        text-align: center;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Welcome to MessageApp! 👋</h1>
                    </div>
                    <div class="content">
                        <p>Hi <strong>{user_name}</strong>,</p>
                        <p>Thank you for creating an account with MessageApp! We're excited to have you on board.</p>
                        <p>To get started, please verify your email address by clicking the button below:</p>
                        <center>
                            <a href="{verification_url}" class="button">Verify Email Address</a>
                        </center>
                        <p>Or copy and paste this link in your browser:</p>
                        <p><code>{verification_url}</code></p>
                        <p>This link will expire in 24 hours.</p>
                        <p>If you didn't create this account, please ignore this email.</p>
                        <p>Best regards,<br>The MessageApp Team</p>
                    </div>
                    <div class="footer">
                        <p>© 2026 MessageApp. All rights reserved.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        return {
            "subject": "Welcome to MessageApp - Verify Your Email",
            "html": html_body,
        }

    @staticmethod
    def email_verification_reminder(user_name: str, verification_url: str) -> Dict[str, str]:
        """
        Email template for resending email verification.

        Args:
            user_name: User's display name
            verification_url: URL to verify email

        Returns:
            Dictionary with subject and HTML body
        """
        html_body = f"""
        <html>
            <head>
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                        background-color: #f5f5f5;
                        color: #333;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        padding: 20px;
                        background-color: white;
                        border-radius: 8px;
                        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                    }}
                    .header {{
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 30px;
                        border-radius: 8px 8px 0 0;
                        text-align: center;
                    }}
                    .header h1 {{
                        margin: 0;
                        font-size: 24px;
                    }}
                    .content {{
                        padding: 30px;
                    }}
                    .button {{
                        display: inline-block;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 12px 30px;
                        border-radius: 6px;
                        text-decoration: none;
                        font-weight: 600;
                        margin: 20px 0;
                    }}
                    .button:hover {{
                        opacity: 0.9;
                    }}
                    .footer {{
                        border-top: 1px solid #eee;
                        padding-top: 20px;
                        font-size: 12px;
                        color: #666;
                        text-align: center;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Verify Your Email 📧</h1>
                    </div>
                    <div class="content">
                        <p>Hi <strong>{user_name}</strong>,</p>
                        <p>We noticed that you haven't verified your email address yet. Verifying your email helps keep your account secure and unlocks all MessageApp features.</p>
                        <p>Click the button below to verify your email:</p>
                        <center>
                            <a href="{verification_url}" class="button">Verify Email</a>
                        </center>
                        <p>Or copy and paste this link:</p>
                        <p><code>{verification_url}</code></p>
                        <p>This link will expire in 24 hours.</p>
                        <p>If you have any questions, feel free to contact us.</p>
                        <p>Best regards,<br>The MessageApp Team</p>
                    </div>
                    <div class="footer">
                        <p>© 2026 MessageApp. All rights reserved.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        return {
            "subject": "Verify Your Email - MessageApp",
            "html": html_body,
        }

    @staticmethod
    def password_reset_email(user_name: str, reset_url: str) -> Dict[str, str]:
        """
        Email template for password reset.

        Args:
            user_name: User's display name
            reset_url: URL to reset password

        Returns:
            Dictionary with subject and HTML body
        """
        html_body = f"""
        <html>
            <head>
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                        background-color: #f5f5f5;
                        color: #333;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        padding: 20px;
                        background-color: white;
                        border-radius: 8px;
                        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                    }}
                    .header {{
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 30px;
                        border-radius: 8px 8px 0 0;
                        text-align: center;
                    }}
                    .header h1 {{
                        margin: 0;
                        font-size: 24px;
                    }}
                    .alert {{
                        background-color: #fff3cd;
                        border-left: 4px solid #ffc107;
                        padding: 12px;
                        margin: 20px 0;
                        border-radius: 4px;
                    }}
                    .content {{
                        padding: 30px;
                    }}
                    .button {{
                        display: inline-block;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 12px 30px;
                        border-radius: 6px;
                        text-decoration: none;
                        font-weight: 600;
                        margin: 20px 0;
                    }}
                    .button:hover {{
                        opacity: 0.9;
                    }}
                    .footer {{
                        border-top: 1px solid #eee;
                        padding-top: 20px;
                        font-size: 12px;
                        color: #666;
                        text-align: center;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Reset Your Password 🔐</h1>
                    </div>
                    <div class="content">
                        <p>Hi <strong>{user_name}</strong>,</p>
                        <p>We received a request to reset your password. If you didn't make this request, you can ignore this email.</p>
                        <div class="alert">
                            <strong>⚠️ Security Notice:</strong> This link will expire in 1 hour for your security.
                        </div>
                        <p>To reset your password, click the button below:</p>
                        <center>
                            <a href="{reset_url}" class="button">Reset Password</a>
                        </center>
                        <p>Or copy and paste this link:</p>
                        <p><code>{reset_url}</code></p>
                        <p>If you didn't request a password reset, please ignore this email and your password will remain unchanged.</p>
                        <p>Best regards,<br>The MessageApp Team</p>
                    </div>
                    <div class="footer">
                        <p>© 2026 MessageApp. All rights reserved.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        return {
            "subject": "Reset Your Password - MessageApp",
            "html": html_body,
        }

    @staticmethod
    def password_changed_email(user_name: str) -> dict:
        """
        Email template to notify a user their password was changed.

        Args:
            user_name: User's display name

        Returns:
            Dictionary with subject and HTML body
        """
        html_body = f"""
        <html>
            <head>
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                        background-color: #f5f5f5;
                        color: #333;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        padding: 20px;
                        background-color: white;
                        border-radius: 8px;
                        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                    }}
                    .header {{
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 30px;
                        border-radius: 8px 8px 0 0;
                        text-align: center;
                    }}
                    .header h1 {{
                        margin: 0;
                        font-size: 24px;
                    }}
                    .content {{
                        padding: 30px;
                    }}
                    .alert {{
                        background-color: #d4edda;
                        border-left: 4px solid #28a745;
                        padding: 12px;
                        margin: 20px 0;
                        border-radius: 4px;
                    }}
                    .footer {{
                        border-top: 1px solid #eee;
                        padding-top: 20px;
                        font-size: 12px;
                        color: #666;
                        text-align: center;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Password Changed ✅</h1>
                    </div>
                    <div class="content">
                        <p>Hi <strong>{user_name}</strong>,</p>
                        <div class="alert">
                            <strong>✅ Success:</strong> Your MessageApp password was changed successfully.
                        </div>
                        <p>If you made this change, no further action is needed.</p>
                        <p>If you did <strong>not</strong> make this change, please reset your password immediately and contact support.</p>
                        <p>Best regards,<br>The MessageApp Team</p>
                    </div>
                    <div class="footer">
                        <p>© 2026 MessageApp. All rights reserved.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        return {
            "subject": "Your Password Has Been Changed - MessageApp",
            "html": html_body,
        }



class FriendEmailTemplates:
    """Email templates for friend-related notifications."""

    @staticmethod
    def friend_request_email(sender_name: str, receiver_name: str, profile_url: str) -> Dict[str, str]:
        """
        Email template for friend request notification.

        Args:
            sender_name: Name of user sending friend request
            receiver_name: Name of user receiving request
            profile_url: URL to view sender's profile

        Returns:
            Dictionary with subject and HTML body
        """
        html_body = f"""
        <html>
            <head>
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                        background-color: #f5f5f5;
                        color: #333;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        padding: 20px;
                        background-color: white;
                        border-radius: 8px;
                        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                    }}
                    .header {{
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 30px;
                        border-radius: 8px 8px 0 0;
                        text-align: center;
                    }}
                    .header h1 {{
                        margin: 0;
                        font-size: 24px;
                    }}
                    .content {{
                        padding: 30px;
                    }}
                    .friend-card {{
                        background: #f9f9f9;
                        padding: 20px;
                        border-radius: 8px;
                        margin: 20px 0;
                        text-align: center;
                    }}
                    .button {{
                        display: inline-block;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 10px 20px;
                        border-radius: 6px;
                        text-decoration: none;
                        font-weight: 600;
                        margin: 10px 5px;
                    }}
                    .button:hover {{
                        opacity: 0.9;
                    }}
                    .footer {{
                        border-top: 1px solid #eee;
                        padding-top: 20px;
                        font-size: 12px;
                        color: #666;
                        text-align: center;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>New Friend Request 👋</h1>
                    </div>
                    <div class="content">
                        <p>Hi <strong>{receiver_name}</strong>,</p>
                        <p><strong>{sender_name}</strong> sent you a friend request!</p>
                        <div class="friend-card">
                            <p><strong>{sender_name}</strong> wants to connect with you.</p>
                            <center>
                                <a href="{profile_url}" class="button">View Profile</a>
                            </center>
                        </div>
                        <p>Log in to MessageApp to accept or decline the friend request.</p>
                        <p>Best regards,<br>The MessageApp Team</p>
                    </div>
                    <div class="footer">
                        <p>© 2026 MessageApp. All rights reserved.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        return {
            "subject": f"{sender_name} sent you a friend request",
            "html": html_body,
        }

    @staticmethod
    def friend_request_accepted_email(accepter_name: str, requester_name: str) -> Dict[str, str]:
        """
        Email template for friend request acceptance.

        Args:
            accepter_name: Name of user who accepted the request
            requester_name: Name of original requester

        Returns:
            Dictionary with subject and HTML body
        """
        html_body = f"""
        <html>
            <head>
                <style>
                    body {{
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                        background-color: #f5f5f5;
                        color: #333;
                    }}
                    .container {{
                        max-width: 600px;
                        margin: 0 auto;
                        padding: 20px;
                        background-color: white;
                        border-radius: 8px;
                        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                    }}
                    .header {{
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        color: white;
                        padding: 30px;
                        border-radius: 8px 8px 0 0;
                        text-align: center;
                    }}
                    .header h1 {{
                        margin: 0;
                        font-size: 24px;
                    }}
                    .content {{
                        padding: 30px;
                        text-align: center;
                    }}
                    .footer {{
                        border-top: 1px solid #eee;
                        padding-top: 20px;
                        font-size: 12px;
                        color: #666;
                        text-align: center;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>Friend Request Accepted! 🎉</h1>
                    </div>
                    <div class="content">
                        <p>Great news, <strong>{requester_name}</strong>!</p>
                        <p><strong>{accepter_name}</strong> accepted your friend request.</p>
                        <p>You can now start chatting and sharing messages.</p>
                        <p>Best regards,<br>The MessageApp Team</p>
                    </div>
                    <div class="footer">
                        <p>© 2026 MessageApp. All rights reserved.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        return {
            "subject": f"{accepter_name} accepted your friend request!",
            "html": html_body,
        }
