from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class RestaurantBase(BaseModel):
    name: str
    description: Optional[str] = None
    address: Optional[str] = None


class RestaurantCreate(RestaurantBase):
    pass


class RestaurantUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    address: Optional[str] = None


class RestaurantResponse(RestaurantBase):
    id: int
    owner_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    total_votes: int = 0
    total_points: float = 0.0

    class Config:
        from_attributes = True


class RestaurantWithVotes(RestaurantResponse):
    votes: List[dict] = []


class RestaurantLeaderboard(BaseModel):
    restaurant_id: int
    restaurant_name: str
    unique_voters: int
    total_votes: int
    total_points: float
    rank: int
