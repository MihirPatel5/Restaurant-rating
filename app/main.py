from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.db.database import engine, Base
from app.api import auth, users, restaurants, votes

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Restaurant Voting System",
    description="A web application where authenticated users can vote for their favorite restaurants daily",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["authentication"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(restaurants.router, prefix="/restaurants", tags=["restaurants"])
app.include_router(votes.router, prefix="/votes", tags=["votes"])


@app.get("/")
def read_root():
    return {
        "message": "Welcome to Restaurant Voting System API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
