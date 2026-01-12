from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError, jwt
from app.db.database import get_db
from app.core.config import settings
from app.core.security import verify_token
from app.crud import user as user_crud
from app.models.user import User, UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    username = verify_token(token)
    if username is None:
        raise credentials_exception
    
    db_user = user_crud.get_user_by_username(db, username=username)
    if db_user is None:
        raise credentials_exception
    
    return db_user


async def get_current_active_user(current_user: User = Depends(get_current_user)):
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user


async def get_current_super_user(current_user: User = Depends(get_current_active_user)):
    # Check role in multiple ways to handle different enum/string scenarios
    user_role = current_user.role
    is_super_user = False
    
    if hasattr(user_role, 'value'):
        # It's an enum
        is_super_user = user_role.value == "super_user"
    elif isinstance(user_role, str):
        # It's a string
        is_super_user = user_role == "super_user"
    else:
        # Try to convert to string
        is_super_user = str(user_role) == "super_user"
    
    if not is_super_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions. Super user access required."
        )
    return current_user


async def get_current_verified_user(current_user: User = Depends(get_current_active_user)):
    """Get current user and check if email is verified"""
    if not current_user.is_email_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email verification required. Please verify your email address to continue."
        )
    return current_user


async def get_current_verified_super_user(current_user: User = Depends(get_current_verified_user)):
    """Get current user and check if both email is verified and user is super user"""
    # Check role in multiple ways to handle different enum/string scenarios
    user_role = current_user.role
    is_super_user = False
    
    if hasattr(user_role, 'value'):
        # It's an enum
        is_super_user = user_role.value == "super_user"
    elif isinstance(user_role, str):
        # It's a string
        is_super_user = user_role == "super_user"
    else:
        # Try to convert to string
        is_super_user = str(user_role) == "super_user"
    
    if not is_super_user:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions. Super user access required."
        )
    return current_user
