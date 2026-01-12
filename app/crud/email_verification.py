from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import datetime, timedelta
from typing import Optional, Tuple
from app.models.user import User
from app.models.email_verification import EmailVerification
from app.core.email import generate_verification_token, get_verification_expiration, send_verification_email
from app.core.config import settings


def create_email_verification(db: Session, user: User) -> Tuple[Optional[EmailVerification], str]:
    """Create email verification token and send email"""
    try:
        # Generate token and expiration
        token = generate_verification_token()
        expires_at = get_verification_expiration(settings.EMAIL_VERIFICATION_EXPIRE_HOURS)
        
        # Create email verification record
        email_verification = EmailVerification(
            user_id=user.id,
            token=token,
            expires_at=expires_at
        )
        
        db.add(email_verification)
        
        # Update user with verification token
        user.email_verification_token = token
        user.email_verification_expires = expires_at
        db.commit()
        db.refresh(email_verification)
        
        # Send verification email
        email_sent = send_verification_email(user.email, token)
        
        if email_sent:
            return email_verification, f"Verification email sent to {user.email}. Please check your inbox."
        else:
            return email_verification, "Verification token created but failed to send email. Please contact support."
            
    except Exception as e:
        db.rollback()
        return None, f"Failed to create verification token: {str(e)}"


def verify_email_token(db: Session, token: str) -> Tuple[bool, str, Optional[User]]:
    """Verify email token and activate user account"""
    try:
        # Find verification record
        verification = db.query(EmailVerification).filter(
            and_(
                EmailVerification.token == token,
                EmailVerification.is_used == False,
                EmailVerification.expires_at > datetime.utcnow()
            )
        ).first()
        
        if not verification:
            return False, "Invalid or expired verification token.", None
        
        # Get user
        user = db.query(User).filter(User.id == verification.user_id).first()
        if not user:
            return False, "User not found.", None
        
        # Mark verification as used
        verification.is_used = True
        
        # Update user email verification status
        user.is_email_verified = True
        user.email_verification_token = None
        user.email_verification_expires = None
        
        db.commit()
        
        return True, "Email verified successfully! You can now use your account.", user
        
    except Exception as e:
        db.rollback()
        return False, f"Failed to verify email: {str(e)}", None


def resend_verification_email(db: Session, email: str) -> Tuple[bool, str]:
    """Resend verification email to user"""
    try:
        # Find user by email
        user = db.query(User).filter(User.email == email).first()
        if not user:
            return False, "User with this email not found."
        
        # Check if already verified
        if user.is_email_verified:
            return False, "Email is already verified."
        
        # Create new verification token
        token = generate_verification_token()
        expires_at = get_verification_expiration(settings.EMAIL_VERIFICATION_EXPIRE_HOURS)
        
        # Create email verification record
        email_verification = EmailVerification(
            user_id=user.id,
            token=token,
            expires_at=expires_at
        )
        
        db.add(email_verification)
        
        # Update user with new verification token
        user.email_verification_token = token
        user.email_verification_expires = expires_at
        
        # Mark old verification tokens as used
        old_verifications = db.query(EmailVerification).filter(
            and_(
                EmailVerification.user_id == user.id,
                EmailVerification.is_used == False
            )
        ).all()
        
        for old_verification in old_verifications:
            old_verification.is_used = True
        
        db.commit()
        db.refresh(email_verification)
        
        # Send verification email
        email_sent = send_verification_email(user.email, token)
        
        if email_sent:
            return True, f"Verification email sent to {user.email}. Please check your inbox."
        else:
            return False, "Failed to send verification email. Please contact support."
            
    except Exception as e:
        db.rollback()
        return False, f"Failed to resend verification email: {str(e)}"


def get_user_verification_status(db: Session, user_id: int) -> dict:
    """Get user's email verification status"""
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            return {"verified": False, "message": "User not found"}
        
        return {
            "verified": user.is_email_verified,
            "email": user.email,
            "has_pending_verification": bool(user.email_verification_token),
            "verification_expires": user.email_verification_expires
        }
        
    except Exception as e:
        return {"verified": False, "message": f"Error checking verification status: {str(e)}"}


def cleanup_expired_verifications(db: Session) -> int:
    """Clean up expired email verification tokens"""
    try:
        expired_count = db.query(EmailVerification).filter(
            EmailVerification.expires_at < datetime.utcnow()
        ).count()
        
        db.query(EmailVerification).filter(
            EmailVerification.expires_at < datetime.utcnow()
        ).delete()
        
        db.commit()
        return expired_count
        
    except Exception as e:
        db.rollback()
        return 0
