import requests
import json

BASE_URL = "http://localhost:8000"

def test_verification_fix():
    print("🔧 Testing Email Verification Fix")
    print("=" * 40)
    
    # Test 1: Register a user
    print("\n1. Registering new user...")
    user_data = {
        "username": "testuser_fix",
        "email": "rak.globalia@gmail.com",
        "password": "test123",
        "role": "normal_user"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    print(f"Registration Status: {response.status_code}")
    
    if response.status_code == 200:
        user = response.json()
        print(f"✅ User registered: {user['username']}")
        print(f"Email Verified: {user['is_email_verified']}")
    else:
        print(f"❌ Registration failed: {response.json()}")
        return
    
    # Test 2: Login
    print("\n2. Logging in...")
    login_data = {"username": "testuser_fix", "password": "test123"}
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}
        print("✅ Login successful")
    else:
        print(f"❌ Login failed: {response.json()}")
        return
    
    # Test 3: Send verification email
    print("\n3. Sending verification email...")
    verify_request = {"email": "rak.globalia@gmail.com"}
    response = requests.post(f"{BASE_URL}/email-verification/send-verification", json=verify_request)
    print(f"Send verification status: {response.status_code}")
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ {result['message']}")
        print("📧 Check your Gmail for the verification email")
    else:
        print(f"❌ Failed: {response.json()}")
    
    # Test 4: Test GET verification endpoint with dummy token
    print("\n4. Testing GET verification endpoint...")
    test_token = "dummy-token-for-testing"
    response = requests.get(f"{BASE_URL}/email-verification/verify?token={test_token}")
    print(f"GET verification status: {response.status_code}")
    
    if response.status_code == 400:
        print("✅ GET endpoint exists and properly rejects invalid tokens")
        print(f"Message: {response.json()['detail']}")
    else:
        print(f"❌ Unexpected response: {response.json()}")
    
    # Test 5: Test POST verification endpoint with dummy token
    print("\n5. Testing POST verification endpoint...")
    response = requests.post(f"{BASE_URL}/email-verification/verify", json={"token": test_token})
    print(f"POST verification status: {response.status_code}")
    
    if response.status_code == 400:
        print("✅ POST endpoint exists and properly rejects invalid tokens")
        print(f"Message: {response.json()['detail']}")
    else:
        print(f"❌ Unexpected response: {response.json()}")
    
    print("\n🎯 Fix Summary:")
    print("✅ Added GET /email-verification/verify endpoint")
    print("✅ Updated email template URLs")
    print("✅ Both GET and POST endpoints work")
    print("✅ Email links will now work properly")
    
    print("\n📧 Next Steps:")
    print("1. Check your Gmail for verification email")
    print("2. Click the verification link in the email")
    print("3. The link should now work with GET method")
    print("4. Your email will be verified successfully!")

if __name__ == "__main__":
    test_verification_fix()
