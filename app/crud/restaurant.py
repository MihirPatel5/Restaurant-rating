from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from typing import List, Optional
from app.models.restaurant import Restaurant
from app.models.vote import Vote
from app.schemas.restaurant import RestaurantCreate, RestaurantUpdate


def get_restaurant(db: Session, restaurant_id: int):
    return db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()


def get_restaurants(db: Session, skip: int = 0, limit: int = 100):
    restaurants = db.query(Restaurant).offset(skip).limit(limit).all()
    
    # Add vote counts to each restaurant
    for restaurant in restaurants:
        vote_count = db.query(Vote).filter(Vote.restaurant_id == restaurant.id).count()
        total_points = db.query(func.sum(Vote.points)).filter(Vote.restaurant_id == restaurant.id).scalar() or 0
        restaurant.total_votes = vote_count
        restaurant.total_points = float(total_points)
    
    return restaurants


def get_restaurants_by_owner(db: Session, owner_id: int, skip: int = 0, limit: int = 100):
    restaurants = db.query(Restaurant).filter(Restaurant.owner_id == owner_id).offset(skip).limit(limit).all()
    
    # Add vote counts to each restaurant
    for restaurant in restaurants:
        vote_count = db.query(Vote).filter(Vote.restaurant_id == restaurant.id).count()
        total_points = db.query(func.sum(Vote.points)).filter(Vote.restaurant_id == restaurant.id).scalar() or 0
        restaurant.total_votes = vote_count
        restaurant.total_points = float(total_points)
    
    return restaurants


def create_restaurant(db: Session, restaurant: RestaurantCreate, owner_id: int):
    db_restaurant = Restaurant(**restaurant.model_dump(), owner_id=owner_id)
    db.add(db_restaurant)
    db.commit()
    db.refresh(db_restaurant)
    return db_restaurant


def update_restaurant(db: Session, restaurant_id: int, restaurant_update: RestaurantUpdate, owner_id: int):
    db_restaurant = get_restaurant(db, restaurant_id)
    if not db_restaurant or db_restaurant.owner_id != owner_id:
        return None
    
    update_data = restaurant_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_restaurant, field, value)
    
    db.commit()
    db.refresh(db_restaurant)
    return db_restaurant


def delete_restaurant(db: Session, restaurant_id: int, owner_id: int):
    db_restaurant = get_restaurant(db, restaurant_id)
    if not db_restaurant or db_restaurant.owner_id != owner_id:
        return False
    
    db.delete(db_restaurant)
    db.commit()
    return True


def get_restaurant_votes(db: Session, restaurant_id: int):
    return db.query(Vote).filter(Vote.restaurant_id == restaurant_id).all()


def get_restaurant_leaderboard(db: Session, period: str = "daily", limit: int = 10):
    from datetime import datetime, timedelta
    
    today = datetime.now().date()
    
    if period == "daily":
        start_date = today
        end_date = today
    elif period == "weekly":
        start_date = today - timedelta(days=today.weekday())
        end_date = today
    elif period == "monthly":
        start_date = today.replace(day=1)
        end_date = today
    else:
        start_date = today
        end_date = today
    
    # Get unique voters and total votes for each restaurant
    leaderboard = db.query(
        Restaurant.id,
        Restaurant.name,
        func.count(func.distinct(Vote.user_id)).label('unique_voters'),
        func.count(Vote.id).label('total_votes'),
        func.sum(Vote.points).label('total_points')
    ).join(
        Vote, Restaurant.id == Vote.restaurant_id
    ).filter(
        func.date(Vote.date) >= start_date,
        func.date(Vote.date) <= end_date
    ).group_by(
        Restaurant.id, Restaurant.name
    ).order_by(
        func.count(func.distinct(Vote.user_id)).desc()
    ).limit(limit).all()
    
    return leaderboard
