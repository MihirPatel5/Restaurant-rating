from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database settings
    DATABASE_URL: str = "sqlite:///./restaurant_voting.db"
    
    # Email Configuration
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USE_TLS: bool = True
    SMTP_USERNAME: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    SMTP_FROM_EMAIL: Optional[str] = None
    
    # Frontend URL for verification links
    FRONTEND_URL: str = "http://localhost:3000"
    
    # Email verification settings
    EMAIL_VERIFICATION_EXPIRE_HOURS: int = 24
    PASSWORD_RESET_EXPIRE_MINUTES: int = 60
    
    # Voting settings
    MAX_VOTES_PER_DAY: int = 3
    
    # Vote points configuration
    FIRST_VOTE_POINTS: float = 1.0
    SECOND_VOTE_POINTS: float = 0.5
    THIRD_PLUS_VOTE_POINTS: float = 0.25

    class Config:
        env_file = ".env"


settings = Settings()
