from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Database settings
    DATABASE_URL: str = "sqlite:///./restaurant_voting.db"
    
    # Voting settings
    MAX_VOTES_PER_DAY: int = 3
    
    # Vote points configuration
    FIRST_VOTE_POINTS: float = 1.0
    SECOND_VOTE_POINTS: float = 0.5
    THIRD_PLUS_VOTE_POINTS: float = 0.25

    class Config:
        env_file = ".env"


settings = Settings()
