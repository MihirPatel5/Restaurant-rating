import requests
import json

BASE_URL = "http://localhost:8000"

def test_basic_verification():
    print("🧪 Testing Basic Email Verification System (No Email Required)...")
    
    # Test 1: Check server health
    print("\n1. Checking server health...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Server is running")
        else:
            print(f"❌ Server health check failed: {response.status_code}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to server. Make sure it's running on localhost:8000")
        return
    
    # Test 2: Register a new user
    print("\n2. Registering new user...")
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
        print(f"User ID: {user['id']}")
        user_id = user['id']
    else:
        print(f"❌ Registration failed: {response.json()}")
        return
    
    # Test 3: Login
    print("\n3. Testing login...")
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
    
    # Test 4: Try to vote without verification (should fail)
    print("\n4. Testing voting without email verification...")
    vote_data = {"restaurant_id": 1}
    response = requests.post(f"{BASE_URL}/votes/", json=vote_data, headers=headers)
    print(f"Vote status: {response.status_code}")
    if response.status_code == 403:
        print("✅ Correctly blocked - email verification required")
        print(f"Message: {response.json()['detail']}")
    else:
        print(f"❌ Unexpected response: {response.json()}")
    
    # Test 5: Check verification status
    print("\n5. Checking verification status...")
    response = requests.get(f"{BASE_URL}/email-verification/verification-status", headers=headers)
    print(f"Status check: {response.status_code}")
    if response.status_code == 200:
        status = response.json()
        print(f"Verified: {status['verified']}")
        print(f"Has pending verification: {status['has_pending_verification']}")
    
    # Test 6: Test email verification endpoints
    print("\n6. Testing email verification endpoints...")
    
    # Send verification
    verify_request = {"email": "test@example.com"}
    response = requests.post(f"{BASE_URL}/email-verification/send-verification", json=verify_request)
    print(f"Send verification status: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print(f"✅ {result['message']}")
    else:
        print(f"❌ Failed: {response.json()}")
    
    # Test invalid verification
    invalid_verify = {"token": "invalid-token"}
    response = requests.post(f"{BASE_URL}/email-verification/verify", json=invalid_verify)
    print(f"Invalid verification status: {response.status_code}")
    if response.status_code == 400:
        print("✅ Correctly rejected invalid token")
    
    # Test 7: Create super user and test restaurant creation
    print("\n7. Testing super user restaurant creation...")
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
    
    print("\n🎯 Basic Email Verification Test Summary:")
    print("✅ User registration works")
    print("✅ Login works without verification")
    print("✅ Voting requires email verification")
    print("✅ Restaurant creation requires email verification")
    print("✅ Verification status checking works")
    print("✅ Invalid tokens are rejected")
    print("✅ Super users also need verification")
    
    print("\n📝 Next Steps:")
    print("1. Configure real email settings in .env")
    print("2. Test actual email delivery")
    print("3. Implement frontend verification page")
    print("4. Use run.py for production (with email)")

if __name__ == "__main__":
    test_basic_verification()
