from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class EmailVerificationRequest(BaseModel):
    email: EmailStr


class EmailVerificationResponse(BaseModel):
    message: str
    email_sent: bool
    verification_expires_at: Optional[datetime] = None


class EmailVerificationConfirm(BaseModel):
    token: str


class EmailVerificationResult(BaseModel):
    success: bool
    message: str
    user_id: Optional[int] = None


class ResendVerificationRequest(BaseModel):
    email: EmailStr
