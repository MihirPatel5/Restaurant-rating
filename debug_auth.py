import requests
import json

BASE_URL = "http://localhost:8000"

def debug_auth():
    print("🔍 Debugging Authentication and Roles...")
    
    # Step 1: Check current user info
    print("\n📝 Please login first and get your token")
    print("Then run this script with your token")
    
    token = input("Enter your access token: ").strip()
    headers = {"Authorization": f"Bearer {token}"}
    
    # Get current user info
    print("\n👤 Getting current user info...")
    response = requests.get(f"{BASE_URL}/auth/me", headers=headers)
    print(f"Response status: {response.status_code}")
    
    if response.status_code == 200:
        user = response.json()
        print(f"User data: {json.dumps(user, indent=2)}")
        print(f"Role: {user['role']}")
        print(f"Role type: {type(user['role'])}")
        
        # Test restaurant creation
        print("\n🍽️ Testing restaurant creation...")
        restaurant_data = {
            "name": "Debug Restaurant",
            "description": "Testing permissions",
            "address": "123 Debug St"
        }
        
        response = requests.post(f"{BASE_URL}/restaurants/", json=restaurant_data, headers=headers)
        print(f"Restaurant creation status: {response.status_code}")
        print(f"Response: {response.json()}")
        
    else:
        print(f"Failed to get user info: {response.json()}")

if __name__ == "__main__":
    debug_auth()
