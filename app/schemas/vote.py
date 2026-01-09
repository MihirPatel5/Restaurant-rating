from pydantic import BaseModel
from datetime import datetime


class VoteBase(BaseModel):
    restaurant_id: int


class VoteCreate(VoteBase):
    pass


class VoteResponse(BaseModel):
    id: int
    user_id: int
    restaurant_id: int
    points: float
    vote_number: int
    date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class VoteResult(BaseModel):
    success: bool
    message: str
    points_awarded: float
    vote_number: int
    votes_remaining: int


class DailyVoteSummary(BaseModel):
    date: datetime
    total_votes_cast: int
    unique_voters: int
    restaurants_voted: int


class Winner(BaseModel):
    restaurant_id: int
    restaurant_name: str
    unique_voters: int
    period: str  # "daily", "weekly", "monthly"
    period_start: datetime
    period_end: datetime
