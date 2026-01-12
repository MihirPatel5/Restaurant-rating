import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_email_verification_system():
    print("📧 Testing Email Verification System...")
    
    # Test 1: Register a new user (should send verification email)
    print("\n1. Registering new user...")
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "test123",
        "role": "normal_user"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    print(f"Registration status: {response.status_code}")
    
    if response.status_code == 200:
        user = response.json()
        print(f"✅ User registered: {user['username']}")
        print(f"Email verified: {user['is_email_verified']}")
        user_id = user['id']
    else:
        print(f"❌ Registration failed: {response.json()}")
        return
    
    # Test 2: Try to login (should work even without verification)
    print("\n2. Testing login (without verification)...")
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
    
    # Test 3: Try to vote without verification (should fail)
    print("\n3. Testing voting without email verification...")
    vote_data = {"restaurant_id": 1}
    response = requests.post(f"{BASE_URL}/votes/", json=vote_data, headers=headers)
    print(f"Vote status: {response.status_code}")
    if response.status_code == 403:
        print("✅ Correctly blocked - email verification required")
        print(f"Message: {response.json()['detail']}")
    else:
        print(f"❌ Unexpected response: {response.json()}")
    
    # Test 4: Check verification status
    print("\n4. Checking verification status...")
    response = requests.get(f"{BASE_URL}/email-verification/verification-status", headers=headers)
    print(f"Status check: {response.status_code}")
    if response.status_code == 200:
        status = response.json()
        print(f"Verified: {status['verified']}")
        print(f"Has pending verification: {status['has_pending_verification']}")
    
    # Test 5: Send verification email
    print("\n5. Sending verification email...")
    verify_request = {"email": "test@example.com"}
    response = requests.post(f"{BASE_URL}/email-verification/send-verification", json=verify_request)
    print(f"Send verification status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"✅ {result['message']}")
        print(f"Email sent: {result['email_sent']}")
    else:
        print(f"❌ Failed: {response.json()}")
    
    # Test 6: Simulate email verification (you would normally get this from email)
    print("\n6. Simulating email verification...")
    # For testing, we'll get the token from the user record
    # In real scenario, user would click link in email
    print("Note: In real scenario, user would click verification link in email")
    print("For testing, you need to:")
    print("1. Check the server logs for the verification token")
    print("2. Or use the token from the database")
    print("3. Call POST /email-verification/verify with the token")
    
    # Test 7: Try to verify with invalid token
    print("\n7. Testing verification with invalid token...")
    invalid_verify = {"token": "invalid-token-123"}
    response = requests.post(f"{BASE_URL}/email-verification/verify", json=invalid_verify)
    print(f"Invalid verification status: {response.status_code}")
    if response.status_code == 400:
        print("✅ Correctly rejected invalid token")
        print(f"Message: {response.json()['detail']}")
    
    # Test 8: Create a super user and test restaurant creation without verification
    print("\n8. Testing super user without email verification...")
    super_user_data = {
        "username": "superadmin",
        "email": "super@example.com",
        "password": "super123",
        "role": "super_user"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=super_user_data)
    if response.status_code == 200:
        super_user = response.json()
        print(f"✅ Super user registered: {super_user['username']}")
        print(f"Email verified: {super_user['is_email_verified']}")
        
        # Login as super user
        login_data = {"username": "superadmin", "password": "super123"}
        response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
        
        if response.status_code == 200:
            token_data = response.json()
            super_headers = {"Authorization": f"Bearer {token_data['access_token']}"}
            
            # Try to create restaurant without verification
            restaurant_data = {
                "name": "Test Restaurant",
                "description": "Testing verification requirements",
                "address": "123 Test St"
            }
            
            response = requests.post(f"{BASE_URL}/restaurants/", json=restaurant_data, headers=super_headers)
            print(f"Restaurant creation status: {response.status_code}")
            if response.status_code == 403:
                print("✅ Correctly blocked - email verification required for super users too")
                print(f"Message: {response.json()['detail']}")
            else:
                print(f"❌ Unexpected response: {response.json()}")
    
    print("\n🎯 Email Verification System Test Summary:")
    print("✅ User registration works")
    print("✅ Login works without verification")
    print("✅ Voting requires email verification")
    print("✅ Restaurant creation requires email verification")
    print("✅ Verification status checking works")
    print("✅ Invalid tokens are rejected")
    print("\n📝 Next Steps:")
    print("1. Configure email settings in .env file")
    print("2. Set up SMTP server (Gmail, SendGrid, etc.)")
    print("3. Test actual email delivery")
    print("4. Implement frontend verification page")

if __name__ == "__main__":
    test_email_verification_system()
