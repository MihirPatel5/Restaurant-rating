from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.crud import user as user_crud
from app.schemas.user import UserResponse, UserUpdate, UserVoteStatus
from app.api.deps import get_current_active_user, get_current_super_user
from app.models.user import User, UserRole

router = APIRouter()


@router.get("/", response_model=List[UserResponse])
def read_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_user)  # Only super users can read all users
):
    users = user_crud.get_users(db, skip=skip, limit=limit)
    return users


@router.get("/{user_id}", response_model=UserResponse)
def read_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Users can only read their own profile, super users can read any
    if current_user.role != UserRole.SUPER_USER and current_user.role.value != "super_user" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    db_user = user_crud.get_user(db, user_id=user_id)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Users can only update their own profile, super users can update any
    if current_user.role != UserRole.SUPER_USER and current_user.role.value != "super_user" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    # Only super users can change roles
    if current_user.role != UserRole.SUPER_USER and current_user.role.value != "super_user" and user_update.role is not None:
        raise HTTPException(status_code=403, detail="Not enough permissions to change role")
    
    db_user = user_crud.update_user(db, user_id=user_id, user_update=user_update)
    if db_user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user


@router.get("/{user_id}/vote-status", response_model=UserVoteStatus)
def get_user_vote_status(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # Users can only check their own vote status, super users can check any
    if current_user.role != UserRole.SUPER_USER and current_user.role.value != "super_user" and current_user.id != user_id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    
    votes_today = user_crud.get_user_votes_today(db, user_id)
    votes_remaining = user_crud.get_user_votes_remaining(db, user_id)
    
    return UserVoteStatus(
        user_id=user_id,
        votes_remaining_today=votes_remaining,
        daily_votes_used=len(votes_today)
    )
