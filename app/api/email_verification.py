from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.crud import email_verification as email_crud, user as user_crud
from app.schemas.email_verification import (
    EmailVerificationRequest, EmailVerificationResponse,
    EmailVerificationConfirm, EmailVerificationResult,
    ResendVerificationRequest
)
from app.schemas.user import UserResponse
from app.api.deps import get_current_active_user
from app.models.user import User

router = APIRouter()


@router.post("/send-verification", response_model=EmailVerificationResponse)
def send_verification_email(
    request: EmailVerificationRequest,
    db: Session = Depends(get_db)
):
    """Send verification email to user"""
    # Find user by email
    user = user_crud.get_user_by_email(db, email=request.email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User with this email not found"
        )
    
    # Check if already verified
    if user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already verified"
        )
    
    # Create and send verification
    verification, message = email_crud.create_email_verification(db, user)
    
    if verification is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=message
        )
    
    return EmailVerificationResponse(
        message=message,
        email_sent=True,
        verification_expires_at=verification.expires_at
    )


@router.post("/resend-verification", response_model=EmailVerificationResponse)
def resend_verification_email(
    request: ResendVerificationRequest,
    db: Session = Depends(get_db)
):
    """Resend verification email to user"""
    success, message = email_crud.resend_verification_email(db, request.email)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return EmailVerificationResponse(
        message=message,
        email_sent=True
    )


@router.post("/verify", response_model=EmailVerificationResult)
def verify_email(
    request: EmailVerificationConfirm,
    db: Session = Depends(get_db)
):
    """Verify email using token"""
    success, message, user = email_crud.verify_email_token(db, request.token)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return EmailVerificationResult(
        success=True,
        message=message,
        user_id=user.id
    )


@router.get("/verify", response_model=EmailVerificationResult)
def verify_email_get(
    token: str,
    db: Session = Depends(get_db)
):
    """Verify email using token (GET method for email links)"""
    success, message, user = email_crud.verify_email_token(db, token)
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=message
        )
    
    return EmailVerificationResult(
        success=True,
        message=message,
        user_id=user.id
    )


@router.get("/verification-status", response_model=dict)
def get_verification_status(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get current user's email verification status"""
    status = email_crud.get_user_verification_status(db, current_user.id)
    return status


@router.post("/verify-current-user", response_model=UserResponse)
def verify_current_user_email(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Send verification email to current logged-in user"""
    # Check if already verified
    if current_user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is already verified"
        )
    
    # Create and send verification
    verification, message = email_crud.create_email_verification(db, current_user)
    
    if verification is None:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=message
        )
    
    # Return updated user info
    db.refresh(current_user)
    return current_user


@router.post("/cleanup-expired")
def cleanup_expired_verifications(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Clean up expired verification tokens (admin only)"""
    # Only allow super users to cleanup
    from app.models.user import UserRole
    if current_user.role != UserRole.SUPER_USER and current_user.role.value != "super_user":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only super users can cleanup expired tokens"
        )
    
    cleaned_count = email_crud.cleanup_expired_verifications(db)
    
    return {
        "message": f"Cleaned up {cleaned_count} expired verification tokens",
        "cleaned_count": cleaned_count
    }
