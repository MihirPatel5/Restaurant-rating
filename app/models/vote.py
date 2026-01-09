from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base


class Vote(Base):
    __tablename__ = "votes"
    __table_args__ = (
        UniqueConstraint('user_id', 'restaurant_id', 'date', name='unique_user_restaurant_vote_per_day'),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False)
    points = Column(Float, nullable=False)  # 1.0, 0.5, 0.25 based on vote number
    vote_number = Column(Integer, nullable=False)  # 1st, 2nd, 3rd+ vote on same restaurant
    date = Column(DateTime(timezone=True), server_default=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="votes")
    restaurant = relationship("Restaurant", back_populates="votes")
