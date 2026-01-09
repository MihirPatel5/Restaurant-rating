import requests
import json

BASE_URL = "http://localhost:8000"

def debug_roles():
    print("🔍 Debugging Role Issues...")
    
    # Step 1: Register a super user
    super_user_data = {
        "username": "admin",
        "email": "admin@example.com",
        "password": "admin123",
        "role": "super_user"
    }
    
    print("📝 Registering super user...")
    response = requests.post(f"{BASE_URL}/auth/register", json=super_user_data)
    print(f"Registration response: {response.status_code}")
    
    if response.status_code == 200:
        user = response.json()
        print(f"✅ User created: {json.dumps(user, indent=2)}")
        print(f"Role type: {type(user['role'])}")
        print(f"Role value: {user['role']}")
    else:
        print(f"❌ Registration failed: {response.json()}")
        return
    
    # Step 2: Login
    print("\n🔐 Logging in...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    print(f"Login response: {response.status_code}")
    
    if response.status_code == 200:
        token_data = response.json()
        access_token = token_data["access_token"]
        headers = {"Authorization": f"Bearer {access_token}"}
        print("✅ Login successful")
        
        # Step 3: Get current user info
        print("\n👤 Getting current user info...")
        response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        print(f"Current user response: {response.status_code}")
        
        if response.status_code == 200:
            current_user = response.json()
            print(f"✅ Current user: {json.dumps(current_user, indent=2)}")
            print(f"Role type: {type(current_user['role'])}")
            print(f"Role value: {current_user['role']}")
        
        # Step 4: Try to create restaurant
        print("\n🍽️ Trying to create restaurant...")
        restaurant_data = {
            "name": "Test Restaurant",
            "description": "Debug test restaurant",
            "address": "123 Debug St"
        }
        
        response = requests.post(f"{BASE_URL}/restaurants/", json=restaurant_data, headers=headers)
        print(f"Create restaurant response: {response.status_code}")
        
        if response.status_code == 200:
            restaurant = response.json()
            print(f"✅ Restaurant created: {json.dumps(restaurant, indent=2)}")
        else:
            print(f"❌ Restaurant creation failed: {response.json()}")
    else:
        print(f"❌ Login failed: {response.json()}")

if __name__ == "__main__":
    debug_roles()
