from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from app.db.database import engine, Base
from app.api import auth, users, restaurants, votes, email_verification

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Restaurant Voting System API",
    description="A comprehensive restaurant voting and rating system with user authentication and role-based access control",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8000"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["Authentication"])
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(restaurants.router, prefix="/restaurants", tags=["Restaurants"])
app.include_router(votes.router, prefix="/votes", tags=["Votes"])
app.include_router(email_verification.router, prefix="/email-verification", tags=["Email Verification"])


@app.get("/")
def read_root():
    return {
        "message": "Welcome to Restaurant Voting System API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy", "version": "1.0.0"}
