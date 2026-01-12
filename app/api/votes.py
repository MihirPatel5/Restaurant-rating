from typing import List, Optional
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.crud import vote as vote_crud, restaurant as restaurant_crud
from app.schemas.vote import VoteCreate, VoteResponse, VoteResult, DailyVoteSummary, Winner
from app.api.deps import get_current_active_user, get_current_verified_user
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=VoteResult)
def create_vote(
    vote: VoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_verified_user)  # Only verified users can vote
):
    # Check if restaurant exists
    restaurant = restaurant_crud.get_restaurant(db, restaurant_id=vote.restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Create vote
    db_vote, message = vote_crud.create_vote(
        db=db, vote=vote, user_id=current_user.id
    )
    
    if db_vote is None:
        raise HTTPException(status_code=400, detail=message)
    
    votes_remaining = vote_crud.get_user_votes_remaining(db, current_user.id)
    
    return VoteResult(
        success=True,
        message=message,
        points_awarded=db_vote.points,
        vote_number=db_vote.vote_number,
        votes_remaining=votes_remaining
    )


@router.get("/my-votes", response_model=List[VoteResponse])
def read_my_votes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    votes = vote_crud.get_user_votes(db, user_id=current_user.id, skip=skip, limit=limit)
    return votes


@router.get("/restaurant/{restaurant_id}", response_model=List[VoteResponse])
def read_restaurant_votes(
    restaurant_id: int,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    # Check if restaurant exists
    restaurant = restaurant_crud.get_restaurant(db, restaurant_id=restaurant_id)
    if not restaurant:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    votes = vote_crud.get_restaurant_votes(db, restaurant_id=restaurant_id, skip=skip, limit=limit)
    return votes


@router.get("/summary/daily", response_model=DailyVoteSummary)
def get_daily_summary(
    target_date: Optional[date] = Query(None, description="Date for summary (YYYY-MM-DD), defaults to today"),
    db: Session = Depends(get_db)
):
    if target_date is None:
        target_date = date.today()
    
    summary = vote_crud.get_daily_vote_summary(db, target_date)
    return DailyVoteSummary(**summary)


@router.get("/winners/{period}", response_model=Winner)
def get_winner(
    period: str,  # "daily", "weekly", "monthly"
    target_date: Optional[date] = Query(None, description="Date for winner calculation (YYYY-MM-DD), defaults to today"),
    db: Session = Depends(get_db)
):
    if period not in ["daily", "weekly", "monthly"]:
        raise HTTPException(status_code=400, detail="Period must be 'daily', 'weekly', or 'monthly'")
    
    winner = vote_crud.get_winner_by_period(db, period=period, target_date=target_date)
    
    if not winner:
        raise HTTPException(status_code=404, detail=f"No winner found for {period} period")
    
    return Winner(**winner)
