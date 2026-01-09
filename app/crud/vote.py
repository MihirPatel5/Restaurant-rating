from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import date, datetime, timedelta
from typing import List, Optional
from app.models.vote import Vote
from app.models.restaurant import Restaurant
from app.schemas.vote import VoteCreate
from app.core.security import calculate_vote_points


def create_vote(db: Session, vote: VoteCreate, user_id: int, max_votes_per_day: int = 3):
    # Check if user has votes remaining today
    today = date.today()
    votes_today = db.query(Vote).filter(
        and_(Vote.user_id == user_id, func.date(Vote.date) == today)
    ).count()
    
    if votes_today >= max_votes_per_day:
        return None, "No votes remaining for today"
    
    # Check if user already voted for this restaurant today
    existing_vote = db.query(Vote).filter(
        and_(
            Vote.user_id == user_id,
            Vote.restaurant_id == vote.restaurant_id,
            func.date(Vote.date) == today
        )
    ).first()
    
    if existing_vote:
        # This is an additional vote on the same restaurant
        vote_number = db.query(Vote).filter(
            and_(
                Vote.user_id == user_id,
                Vote.restaurant_id == vote.restaurant_id,
                func.date(Vote.date) == today
            )
        ).count() + 1
    else:
        # First vote on this restaurant today
        vote_number = 1
    
    # Calculate points based on vote number
    points = calculate_vote_points(vote_number)
    
    # Create the vote
    db_vote = Vote(
        user_id=user_id,
        restaurant_id=vote.restaurant_id,
        points=points,
        vote_number=vote_number,
        date=datetime.now()
    )
    
    db.add(db_vote)
    db.commit()
    db.refresh(db_vote)
    
    votes_remaining = max_votes_per_day - (votes_today + 1)
    
    return db_vote, f"Vote successful! {points} points awarded. {votes_remaining} votes remaining today."


def get_user_votes(db: Session, user_id: int, skip: int = 0, limit: int = 100):
    return db.query(Vote).filter(Vote.user_id == user_id).offset(skip).limit(limit).all()


def get_user_votes_remaining(db: Session, user_id: int, max_votes_per_day: int = 3):
    """Calculate remaining votes for a user today"""
    today = date.today()
    votes_today = db.query(Vote).filter(
        and_(Vote.user_id == user_id, func.date(Vote.date) == today)
    ).count()
    
    return max(0, max_votes_per_day - votes_today)


def get_user_votes_today(db: Session, user_id: int):
    """Get all votes made by user today"""
    today = date.today()
    return db.query(Vote).filter(
        and_(Vote.user_id == user_id, func.date(Vote.date) == today)
    ).all()


def get_restaurant_votes(db: Session, restaurant_id: int, skip: int = 0, limit: int = 100):
    return db.query(Vote).filter(Vote.restaurant_id == restaurant_id).offset(skip).limit(limit).all()


def get_votes_by_date(db: Session, target_date: date):
    return db.query(Vote).filter(func.date(Vote.date) == target_date).all()


def get_daily_vote_summary(db: Session, target_date: date):
    votes = get_votes_by_date(db, target_date)
    
    unique_voters = len(set(vote.user_id for vote in votes))
    restaurants_voted = len(set(vote.restaurant_id for vote in votes))
    total_votes = len(votes)
    
    return {
        "date": target_date,
        "total_votes_cast": total_votes,
        "unique_voters": unique_voters,
        "restaurants_voted": restaurants_voted
    }


def get_weekly_vote_summary(db: Session, start_date: date, end_date: date):
    votes = db.query(Vote).filter(
        and_(
            func.date(Vote.date) >= start_date,
            func.date(Vote.date) <= end_date
        )
    ).all()
    
    unique_voters = len(set(vote.user_id for vote in votes))
    restaurants_voted = len(set(vote.restaurant_id for vote in votes))
    total_votes = len(votes)
    
    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_votes_cast": total_votes,
        "unique_voters": unique_voters,
        "restaurants_voted": restaurants_voted
    }


def get_monthly_vote_summary(db: Session, year: int, month: int):
    votes = db.query(Vote).filter(
        and_(
            func.extract('year', Vote.date) == year,
            func.extract('month', Vote.date) == month
        )
    ).all()
    
    unique_voters = len(set(vote.user_id for vote in votes))
    restaurants_voted = len(set(vote.restaurant_id for vote in votes))
    total_votes = len(votes)
    
    return {
        "year": year,
        "month": month,
        "total_votes_cast": total_votes,
        "unique_voters": unique_voters,
        "restaurants_voted": restaurants_voted
    }


def get_winner_by_period(db: Session, period: str, target_date: Optional[date] = None):
    if target_date is None:
        target_date = date.today()
    
    if period == "daily":
        start_date = target_date
        end_date = target_date
    elif period == "weekly":
        # Get start of week (Monday)
        start_date = target_date - timedelta(days=target_date.weekday())
        end_date = start_date + timedelta(days=6)
    elif period == "monthly":
        start_date = target_date.replace(day=1)
        # Get end of month
        if target_date.month == 12:
            end_date = target_date.replace(year=target_date.year + 1, month=1, day=1) - timedelta(days=1)
        else:
            end_date = target_date.replace(month=target_date.month + 1, day=1) - timedelta(days=1)
    else:
        return None
    
    # Get restaurant with most unique voters in the period
    winner = db.query(
        Restaurant.id,
        Restaurant.name,
        func.count(func.distinct(Vote.user_id)).label('unique_voters')
    ).join(
        Vote, Restaurant.id == Vote.restaurant_id
    ).filter(
        and_(
            func.date(Vote.date) >= start_date,
            func.date(Vote.date) <= end_date
        )
    ).group_by(
        Restaurant.id, Restaurant.name
    ).order_by(
        func.count(func.distinct(Vote.user_id)).desc()
    ).first()
    
    if winner:
        return {
            "restaurant_id": winner.id,
            "restaurant_name": winner.name,
            "unique_voters": winner.unique_voters,
            "period": period,
            "period_start": start_date,
            "period_end": end_date
        }
    
    return None
