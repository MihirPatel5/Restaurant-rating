import os
from app.db.database import Base, engine
from app.models import *  # Import all models including EmailVerification

def reset_database():
    """Delete and recreate the database with new schema including email verification"""
    db_file = "restaurant_voting.db"
    
    # Delete existing database file
    if os.path.exists(db_file):
        os.remove(db_file)
        print(f"✅ Deleted existing database: {db_file}")
    
    # Create new database with updated schema
    Base.metadata.create_all(bind=engine)
    print(f"✅ Created new database with email verification fields")
    
    print("🎉 Database reset complete! Email verification system is ready.")
    print("\n📧 Email Verification Features:")
    print("- Users must verify email to vote and create restaurants")
    print("- Verification emails are sent automatically on registration")
    print("- Super users also need email verification for admin functions")
    print("- Email verification tokens expire in 24 hours")
    print("- Users can resend verification emails")
    
    print("\n⚙️  Setup Required:")
    print("1. Copy .env.example to .env")
    print("2. Configure SMTP settings in .env")
    print("3. Test email delivery with: python test_email_verification.py")

if __name__ == "__main__":
    reset_database()
