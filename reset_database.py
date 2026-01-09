import os
from app.db.database import Base, engine
from app.models import *  # Import all models

def reset_database():
    """Delete and recreate the database with new schema"""
    db_file = "restaurant_voting.db"
    
    # Delete existing database file
    if os.path.exists(db_file):
        os.remove(db_file)
        print(f"✅ Deleted existing database: {db_file}")
    
    # Create new database with updated schema
    Base.metadata.create_all(bind=engine)
    print(f"✅ Created new database with role column")
    
    print("🎉 Database reset complete! You can now register users with roles.")

if __name__ == "__main__":
    reset_database()
