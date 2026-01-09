import requests
import json

# Base URL
BASE_URL = "http://localhost:8000"

def test_api():
    print("Testing Restaurant Voting System API with Role-Based Access Control...")
    
    # Test health endpoint
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Health check: {response.status_code} - {response.json()}")
    except requests.exceptions.ConnectionError:
        print("❌ Server is not running. Please start the server first with: python run.py")
        return
    
    # Test root endpoint
    response = requests.get(f"{BASE_URL}/")
    print(f"Root endpoint: {response.status_code} - {response.json()}")
    
    # Register a normal user
    normal_user_data = {
        "username": "normaluser",
        "email": "normal@example.com",
        "password": "normalpassword",
        "role": "normal_user"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=normal_user_data)
    print(f"Normal user registration: {response.status_code}")
    if response.status_code == 200:
        normal_user = response.json()
        print(f"✅ Normal user created: {normal_user}")
    else:
        print(f"Registration error: {response.json()}")
    
    # Register a super user (first user can be super user)
    super_user_data = {
        "username": "superuser",
        "email": "super@example.com",
        "password": "superpassword",
        "role": "super_user"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=super_user_data)
    print(f"Super user registration: {response.status_code}")
    if response.status_code == 200:
        super_user = response.json()
        print(f"✅ Super user created: {super_user}")
    else:
        print(f"Super user registration error: {response.json()}")
    
    # Login as normal user
    login_data = {
        "username": "normaluser",
        "password": "normalpassword"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    print(f"Normal user login: {response.status_code}")
    if response.status_code == 200:
        normal_token_data = response.json()
        normal_access_token = normal_token_data["access_token"]
        normal_headers = {"Authorization": f"Bearer {normal_access_token}"}
        print("✅ Normal user login successful")
        
        # Test normal user trying to create restaurant (should fail)
        restaurant_data = {
            "name": "Normal User Restaurant",
            "description": "This should fail",
            "address": "123 Test St"
        }
        
        response = requests.post(f"{BASE_URL}/restaurants/", json=restaurant_data, headers=normal_headers)
        print(f"Normal user creating restaurant: {response.status_code}")
        if response.status_code == 403:
            print("✅ Correctly blocked normal user from creating restaurant")
        else:
            print(f"❌ Should have been blocked: {response.json()}")
        
        # Test normal user trying to read all users (should fail)
        response = requests.get(f"{BASE_URL}/users/", headers=normal_headers)
        print(f"Normal user reading all users: {response.status_code}")
        if response.status_code == 403:
            print("✅ Correctly blocked normal user from reading all users")
        else:
            print(f"❌ Should have been blocked: {response.json()}")
        
        # Test normal user voting (should work)
        # First, we need a restaurant to vote for (will be created by super user)
    
    # Login as super user
    super_login_data = {
        "username": "superuser",
        "password": "superpassword"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=super_login_data)
    print(f"Super user login: {response.status_code}")
    if response.status_code == 200:
        super_token_data = response.json()
        super_access_token = super_token_data["access_token"]
        super_headers = {"Authorization": f"Bearer {super_access_token}"}
        print("✅ Super user login successful")
        
        # Test super user creating restaurant (should work)
        restaurant_data = {
            "name": "Super User Restaurant",
            "description": "Created by super user",
            "address": "456 Super St"
        }
        
        response = requests.post(f"{BASE_URL}/restaurants/", json=restaurant_data, headers=super_headers)
        print(f"Super user creating restaurant: {response.status_code}")
        if response.status_code == 200:
            restaurant = response.json()
            restaurant_id = restaurant["id"]
            print(f"✅ Restaurant created: {restaurant}")
            
            # Now test normal user voting
            vote_data = {"restaurant_id": restaurant_id}
            response = requests.post(f"{BASE_URL}/votes/", json=vote_data, headers=normal_headers)
            print(f"Normal user voting: {response.status_code}")
            if response.status_code == 200:
                vote_result = response.json()
                print(f"✅ Vote successful: {vote_result}")
            
            # Get vote status
            response = requests.get(f"{BASE_URL}/users/{normal_user['id']}/vote-status", headers=normal_headers)
            print(f"Vote status: {response.status_code} - {response.json()}")
            
            # Get leaderboard
            response = requests.get(f"{BASE_URL}/restaurants/leaderboard/daily")
            print(f"Daily leaderboard: {response.status_code} - {response.json()}")
        
        # Test super user reading all users (should work)
        response = requests.get(f"{BASE_URL}/users/", headers=super_headers)
        print(f"Super user reading all users: {response.status_code}")
        if response.status_code == 200:
            users = response.json()
            print(f"✅ Super user can read all users: {len(users)} users found")

if __name__ == "__main__":
    test_api()
