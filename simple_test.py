import requests
import json

BASE_URL = "http://localhost:8000"

def simple_test():
    print("🧪 Simple Super User Test...")
    
    # Reset and create fresh super user
    print("1. Creating super user...")
    user_data = {
        "username": "superadmin",
        "email": "super@admin.com",
        "password": "super123",
        "role": "super_user"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=user_data)
    if response.status_code == 200:
        print("✅ Super user created")
    else:
        print(f"❌ Registration failed: {response.json()}")
        return
    
    # Login
    print("2. Logging in...")
    login_data = {"username": "superadmin", "password": "super123"}
    response = requests.post(f"{BASE_URL}/auth/login", data=login_data)
    
    if response.status_code == 200:
        token = response.json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        print("✅ Login successful")
        
        # Check user info
        print("3. Checking user info...")
        response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
        if response.status_code == 200:
            user = response.json()
            print(f"User role: {user['role']} (type: {type(user['role'])})")
        
        # Create restaurant
        print("4. Creating restaurant...")
        restaurant_data = {
            "name": "Super User Restaurant",
            "description": "Created by super user",
            "address": "123 Super Street"
        }
        
        response = requests.post(f"{BASE_URL}/restaurants/", json=restaurant_data, headers=headers)
        print(f"Restaurant creation: {response.status_code}")
        if response.status_code == 200:
            print("✅ Restaurant created successfully!")
            print(f"Response: {response.json()}")
        else:
            print(f"❌ Failed: {response.json()}")
    else:
        print(f"❌ Login failed: {response.json()}")

if __name__ == "__main__":
    simple_test()
