import secrets
from datetime import datetime, timedelta
from typing import Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.core.config import settings


def generate_verification_token() -> str:
    """Generate a secure verification token"""
    return secrets.token_urlsafe(32)


def get_verification_expiration(hours: int = 24) -> datetime:
    """Get verification token expiration time"""
    return datetime.utcnow() + timedelta(hours=hours)


def send_verification_email(email: str, token: str) -> bool:
    """
    Send verification email to user
    Returns True if email was sent successfully, False otherwise
    """
    try:
        # Create verification URL
        verification_url = f"{settings.FRONTEND_URL}/email-verification/verify?token={token}"
        
        # Create email message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = "Verify Your Email Address - Restaurant Voting System"
        msg['From'] = settings.SMTP_FROM_EMAIL
        msg['To'] = email
        
        # HTML email template
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Email Verification</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px;
                    text-align: center;
                    border-radius: 10px 10px 0 0;
                }}
                .content {{
                    background: #f9f9f9;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }}
                .button {{
                    display: inline-block;
                    padding: 15px 30px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin: 20px 0;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 30px;
                    color: #666;
                    font-size: 12px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🍽️ Restaurant Voting System</h1>
                <h2>Email Verification Required</h2>
            </div>
            
            <div class="content">
                <p>Hi there!</p>
                
                <p>To keep your account secure and ensure authentic reviews, please verify your email address.</p>
                
                <p>We've sent a verification link to your registered email. Click the link below to continue using your account.</p>
                
                <div style="text-align: center;">
                    <a href="{verification_url}" class="button">Verify Email Address</a>
                </div>
                
                <p><strong>Note:</strong> This verification link will expire in 24 hours for security reasons.</p>
                
                <p>If you didn't create an account with us, please ignore this email.</p>
                
                <p>Best regards,<br>
                The Restaurant Voting System Team</p>
            </div>
            
            <div class="footer">
                <p>This is an automated message. Please do not reply to this email.</p>
                <p>If you're having trouble clicking the verification button, copy and paste this URL into your browser:</p>
                <p style="word-break: break-all; color: #667eea;">{verification_url}</p>
            </div>
        </body>
        </html>
        """
        
        # Plain text alternative
        text_content = f"""
        Restaurant Voting System - Email Verification Required
        
        To keep your account secure and ensure authentic reviews, please verify your email address.
        
        We've sent a verification link to your registered email. Click the link below to continue using your account:
        
        {verification_url}
        
        This verification link will expire in 24 hours for security reasons.
        
        If you didn't create an account with us, please ignore this email.
        
        Best regards,
        The Restaurant Voting System Team
        """
        
        # Attach both plain text and HTML versions
        text_part = MIMEText(text_content, 'plain')
        html_part = MIMEText(html_content, 'html')
        
        msg.attach(text_part)
        msg.attach(html_part)
        
        # Send email
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_USE_TLS:
                server.starttls()
            if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
                server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            
            server.send_message(msg)
        
        return True
        
    except Exception as e:
        print(f"Failed to send verification email to {email}: {str(e)}")
        return False


def send_password_reset_email(email: str, token: str) -> bool:
    """
    Send password reset email to user
    Returns True if email was sent successfully, False otherwise
    """
    try:
        # Create reset URL
        reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
        
        # Create email message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = "Reset Your Password - Restaurant Voting System"
        msg['From'] = settings.SMTP_FROM_EMAIL
        msg['To'] = email
        
        # HTML email template
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Password Reset</title>
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px;
                    text-align: center;
                    border-radius: 10px 10px 0 0;
                }}
                .content {{
                    background: #f9f9f9;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }}
                .button {{
                    display: inline-block;
                    padding: 15px 30px;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    text-decoration: none;
                    border-radius: 5px;
                    margin: 20px 0;
                }}
                .footer {{
                    text-align: center;
                    margin-top: 30px;
                    color: #666;
                    font-size: 12px;
                }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🍽️ Restaurant Voting System</h1>
                <h2>Password Reset Request</h2>
            </div>
            
            <div class="content">
                <p>Hi there!</p>
                
                <p>We received a request to reset your password for your Restaurant Voting System account.</p>
                
                <p>Click the button below to reset your password:</p>
                
                <div style="text-align: center;">
                    <a href="{reset_url}" class="button">Reset Password</a>
                </div>
                
                <p><strong>Note:</strong> This reset link will expire in 1 hour for security reasons.</p>
                
                <p>If you didn't request a password reset, please ignore this email and your password will remain unchanged.</p>
                
                <p>Best regards,<br>
                The Restaurant Voting System Team</p>
            </div>
            
            <div class="footer">
                <p>This is an automated message. Please do not reply to this email.</p>
                <p>If you're having trouble clicking the reset button, copy and paste this URL into your browser:</p>
                <p style="word-break: break-all; color: #667eea;">{reset_url}</p>
            </div>
        </body>
        </html>
        """
        
        # Plain text alternative
        text_content = f"""
        Restaurant Voting System - Password Reset Request
        
        We received a request to reset your password for your Restaurant Voting System account.
        
        Click the link below to reset your password:
        
        {reset_url}
        
        This reset link will expire in 1 hour for security reasons.
        
        If you didn't request a password reset, please ignore this email and your password will remain unchanged.
        
        Best regards,
        The Restaurant Voting System Team
        """
        
        # Attach both plain text and HTML versions
        text_part = MIMEText(text_content, 'plain')
        html_part = MIMEText(html_content, 'html')
        
        msg.attach(text_part)
        msg.attach(html_part)
        
        # Send email
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_USE_TLS:
                server.starttls()
            if settings.SMTP_USERNAME and settings.SMTP_PASSWORD:
                server.login(settings.SMTP_USERNAME, settings.SMTP_PASSWORD)
            
            server.send_message(msg)
        
        return True
        
    except Exception as e:
        print(f"Failed to send password reset email to {email}: {str(e)}")
        return False
