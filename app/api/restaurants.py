from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.crud import restaurant as restaurant_crud
from app.schemas.restaurant import (
    RestaurantCreate, RestaurantResponse, RestaurantUpdate, 
    RestaurantLeaderboard
)
from app.api.deps import get_current_active_user, get_current_super_user, get_current_verified_super_user
from app.models.user import User, UserRole

router = APIRouter()


@router.post("/", response_model=RestaurantResponse)
def create_restaurant(
    restaurant: RestaurantCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_verified_super_user)  # Only verified super users can create restaurants
):
    return restaurant_crud.create_restaurant(db=db, restaurant=restaurant, owner_id=current_user.id)


@router.get("/", response_model=List[RestaurantResponse])
def read_restaurants(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    restaurants = restaurant_crud.get_restaurants(db, skip=skip, limit=limit)
    return restaurants


@router.get("/my-restaurants", response_model=List[RestaurantResponse])
def read_my_restaurants(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_user)  # Only super users can view their restaurants
):
    restaurants = restaurant_crud.get_restaurants_by_owner(
        db, owner_id=current_user.id, skip=skip, limit=limit
    )
    return restaurants


@router.get("/{restaurant_id}", response_model=RestaurantResponse)
def read_restaurant(
    restaurant_id: int,
    db: Session = Depends(get_db)
):
    db_restaurant = restaurant_crud.get_restaurant(db, restaurant_id=restaurant_id)
    if db_restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found")
    
    # Add vote counts
    vote_count = len(restaurant_crud.get_restaurant_votes(db, restaurant_id))
    total_points = sum(vote.points for vote in restaurant_crud.get_restaurant_votes(db, restaurant_id))
    db_restaurant.total_votes = vote_count
    db_restaurant.total_points = float(total_points)
    
    return db_restaurant


@router.put("/{restaurant_id}", response_model=RestaurantResponse)
def update_restaurant(
    restaurant_id: int,
    restaurant_update: RestaurantUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_user)  # Only super users can update restaurants
):
    db_restaurant = restaurant_crud.update_restaurant(
        db, restaurant_id=restaurant_id, restaurant_update=restaurant_update, owner_id=current_user.id
    )
    if db_restaurant is None:
        raise HTTPException(status_code=404, detail="Restaurant not found or not enough permissions")
    return db_restaurant


@router.delete("/{restaurant_id}")
def delete_restaurant(
    restaurant_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_super_user)  # Only super users can delete restaurants
):
    success = restaurant_crud.delete_restaurant(
        db, restaurant_id=restaurant_id, owner_id=current_user.id
    )
    if not success:
        raise HTTPException(status_code=404, detail="Restaurant not found or not enough permissions")
    return {"message": "Restaurant deleted successfully"}


@router.get("/leaderboard/{period}", response_model=List[RestaurantLeaderboard])
def get_leaderboard(
    period: str,  # "daily", "weekly", "monthly"
    limit: int = 10,
    db: Session = Depends(get_db)
):
    if period not in ["daily", "weekly", "monthly"]:
        raise HTTPException(status_code=400, detail="Period must be 'daily', 'weekly', or 'monthly'")
    
    leaderboard_data = restaurant_crud.get_restaurant_leaderboard(db, period=period, limit=limit)
    
    leaderboard = []
    for rank, (restaurant_id, restaurant_name, unique_voters, total_votes, total_points) in enumerate(leaderboard_data, 1):
        leaderboard.append(RestaurantLeaderboard(
            restaurant_id=restaurant_id,
            restaurant_name=restaurant_name,
            unique_voters=unique_voters,
            total_votes=total_votes,
            total_points=float(total_points),
            rank=rank
        ))
    
    return leaderboard
