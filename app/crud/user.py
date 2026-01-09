from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import date, datetime
from app.models.user import User
from app.models.vote import Vote
from app.schemas.user import UserCreate, UserUpdate
from app.core.security import get_password_hash, verify_password


def get_user(db: Session, user_id: int):
    return db.query(User).filter(User.id == user_id).first()


def get_user_by_username(db: Session, username: str):
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str):
    return db.query(User).filter(User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100):
    return db.query(User).offset(skip).limit(limit).all()


def create_user(db: Session, user: UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        role=user.role  # Include the role!
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: int, user_update: UserUpdate):
    db_user = get_user(db, user_id)
    if not db_user:
        return None
    
    update_data = user_update.model_dump(exclude_unset=True)
    if "password" in update_data:
        update_data["hashed_password"] = get_password_hash(update_data.pop("password"))
    
    for field, value in update_data.items():
        setattr(db_user, field, value)
    
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, username: str, password: str):
    user = get_user_by_username(db, username)
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user


def get_user_votes_today(db: Session, user_id: int):
    today = date.today()
    return db.query(Vote).filter(
        and_(Vote.user_id == user_id, func.date(Vote.date) == today)
    ).all()


def get_user_votes_remaining(db: Session, user_id: int, max_votes: int = 3):
    today_votes = get_user_votes_today(db, user_id)
    return max_votes - len(today_votes)


def get_user_vote_count_for_restaurant_today(db: Session, user_id: int, restaurant_id: int):
    today = date.today()
    return db.query(Vote).filter(
        and_(
            Vote.user_id == user_id,
            Vote.restaurant_id == restaurant_id,
            func.date(Vote.date) == today
        )
    ).count()
