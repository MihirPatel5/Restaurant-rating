from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.core.config import settings
from app.core.security import create_access_token
from app.crud import user as user_crud
from app.schemas.user import UserCreate, UserResponse, Token
from app.api.deps import get_current_active_user, get_current_super_user
from app.models.user import User, UserRole

router = APIRouter()


@router.post("/register", response_model=UserResponse)
def register(user: UserCreate, db: Session = Depends(get_db)):
    # Check if user already exists
    db_user = user_crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Username already registered"
        )
    
    db_user = user_crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    # TEMPORARILY DISABLED FOR TESTING: Allow super user creation
    # Only allow super user role if no users exist yet (first user setup)
    # if user.role == UserRole.SUPER_USER:
    #     existing_users = user_crud.get_users(db, skip=0, limit=1)
    #     if existing_users:
    #         raise HTTPException(
    #             status_code=403,
    #             detail="Cannot create super user. Super users can only be created by existing super users."
    #         )
    
    # Create new user
    new_user = user_crud.create_user(db=db, user=user)
    
    # Send verification email
    try:
        from app.crud import email_verification as email_crud
        verification, message = email_crud.create_email_verification(db, new_user)
        if verification is None:
            # User created but email failed to send
            print(f"Warning: Failed to send verification email to {user.email}: {message}")
    except Exception as e:
        # User created but email verification setup failed
        print(f"Warning: Email verification setup failed: {str(e)}")
    
    return new_user


@router.post("/create-super-user", response_model=UserResponse)
def create_super_user(
    user: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_user)
):
    # Only existing super users can create new super users
    # Check if user already exists
    db_user = user_crud.get_user_by_username(db, username=user.username)
    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Username already registered"
        )
    
    db_user = user_crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )
    
    # Force role to be super user
    user.role = UserRole.SUPER_USER
    
    # Create super user
    return user_crud.create_user(db=db, user=user)


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    user = user_crud.authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=UserResponse)
def read_users_me(current_user: User = Depends(get_current_active_user)):
    return current_user
