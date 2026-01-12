import requests
import json
import time

BASE_URL = "http://localhost:8000"

def verify_email_backend_only():
    print("🔧 Email Verification - Backend Only")
    print("=" * 50)
    
    # Step 1: Register a user (this will send verification email)
    print("\n1. Registering a new user...")
    user_data = {
        "username": "testuser",
        "email": "rak.globalia@gmail.com",  # Using your configured email
        "password": "test123",
        "role": "normal_user"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    print(f"Registration Status: {response.status_code}")
    
    if response.status_code == 200:
        user = response.json()
        print(f"✅ User registered: {user['username']}")
        print(f"Email: {user['email']}")
        print(f"Email Verified: {user['is_email_verified']}")
        print(f"User ID: {user['id']}")
        user_id = user['id']
    else:
        print(f"❌ Registration failed: {response.json()}")
        return
    
    # Step 2: Login to get token
    print("\n2. Logging in...")
    login_data = {"username": "testuser", "password": "test123"}
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}
        print("✅ Login successful")
    else:
        print(f"❌ Login failed: {response.json()}")
        return
    
    # Step 3: Check verification status (should be false initially)
    print("\n3. Checking verification status...")
    response = requests.get(f"{BASE_URL}/email-verification/verification-status", headers=headers)
    if response.status_code == 200:
        status = response.json()
        print(f"Verified: {status['verified']}")
        print(f"Email: {status['email']}")
        print(f"Has Pending: {status['has_pending_verification']}")
    
    # Step 4: Try to vote (should fail without verification)
    print("\n4. Testing voting without verification...")
    vote_data = {"restaurant_id": 1}
    response = requests.post(f"{BASE_URL}/votes/", json=vote_data, headers=headers)
    print(f"Vote Status: {response.status_code}")
    if response.status_code == 403:
        print("✅ Correctly blocked - email verification required")
        print(f"Message: {response.json()['detail']}")
    else:
        print(f"❌ Unexpected: {response.json()}")
    
    # Step 5: Get verification token from database (for testing)
    print("\n5. Getting verification token...")
    print("Note: In real scenario, user would get this from email")
    print("For testing, we need to get the token from the system")
    
    # You would normally get this from the email, but for testing we can:
    print("\nOptions to get verification token:")
    print("a) Check server console logs when registration happened")
    print("b) Use the verification link sent to your email")
    print("c) Manually check database for the token")
    
    # Step 6: Manual verification process
    print("\n6. Manual Verification Process:")
    print("To verify email, you need to:")
    print("1. Check your Gmail inbox for: rak.globalia@gmail.com")
    print("2. Find the verification email from 'Restaurant Voting System'")
    print("3. Copy the verification token from the email")
    print("4. Use the token with one of these methods:")
    
    while True:
        print("\n" + "="*50)
        print("Verification Options:")
        print("1. Enter token manually")
        print("2. Resend verification email")
        print("3. Check verification status")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            token = input("Enter verification token: ").strip()
            if token:
                print(f"\nVerifying token: {token}")
                response = requests.post(f"{BASE_URL}/email-verification/verify", 
                                     json={"token": token})
                print(f"Verification Status: {response.status_code}")
                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ {result['message']}")
                    print(f"User ID: {result.get('user_id', 'N/A')}")
                    
                    # Test voting after verification
                    print("\n7. Testing voting after verification...")
                    response = requests.post(f"{BASE_URL}/votes/", json=vote_data, headers=headers)
                    print(f"Vote Status: {response.status_code}")
                    if response.status_code == 200:
                        vote_result = response.json()
                        print(f"✅ Vote successful! Points: {vote_result.get('points_awarded', 'N/A')}")
                        return
                    else:
                        print(f"❌ Vote failed: {response.json()}")
                else:
                    print(f"❌ Verification failed: {response.json()}")
            else:
                print("❌ No token entered")
        
        elif choice == "2":
            email = input("Enter email to resend verification: ").strip()
            if email:
                print(f"\nResending verification to: {email}")
                response = requests.post(f"{BASE_URL}/email-verification/resend-verification", 
                                     json={"email": email})
                print(f"Resend Status: {response.status_code}")
                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ {result['message']}")
                else:
                    print(f"❌ Resend failed: {response.json()}")
        
        elif choice == "3":
            print("\nChecking verification status...")
            response = requests.get(f"{BASE_URL}/email-verification/verification-status", headers=headers)
            if response.status_code == 200:
                status = response.json()
                print(f"Verified: {status['verified']}")
                print(f"Email: {status['email']}")
                print(f"Has Pending: {status['has_pending_verification']}")
            else:
                print(f"❌ Status check failed: {response.json()}")
        
        elif choice == "4":
            print("\n👋 Exiting verification process")
            break
        
        else:
            print("❌ Invalid choice. Please enter 1-4.")
        
        time.sleep(1)

if __name__ == "__main__":
    verify_email_backend_only()
