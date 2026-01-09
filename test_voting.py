import requests
import json

BASE_URL = "http://localhost:8000"

def test_voting():
    print("🗳️ Testing Voting System...")
    
    # Get token from user
    token = input("Enter your access token: ").strip()
    headers = {"Authorization": f"Bearer {token}"}
    
    # First, check if there are any restaurants
    print("\n1. Getting available restaurants...")
    response = requests.get(f"{BASE_URL}/restaurants/")
    print(f"Status: {response.status_code}")
    
    if response.status_code == 200:
        restaurants = response.json()
        if not restaurants:
            print("❌ No restaurants found. Please create a restaurant first.")
            return
        
        print(f"Found {len(restaurants)} restaurants:")
        for i, restaurant in enumerate(restaurants):
            print(f"  {i+1}. {restaurant['name']} (ID: {restaurant['id']})")
        
        # Test voting for first restaurant
        restaurant_id = restaurants[0]['id']
        print(f"\n2. Voting for restaurant {restaurant_id}...")
        
        vote_data = {
            "restaurant_id": restaurant_id
        }
        
        response = requests.post(f"{BASE_URL}/votes/", json=vote_data, headers=headers)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            vote_result = response.json()
            print(f"✅ Vote successful!")
            print(f"Points awarded: {vote_result['points_awarded']}")
            print(f"Vote number: {vote_result['vote_number']}")
            print(f"Votes remaining: {vote_result['votes_remaining']}")
            print(f"Message: {vote_result['message']}")
        else:
            print(f"❌ Vote failed: {response.json()}")
        
        # Test getting user's votes
        print("\n3. Getting user's voting history...")
        response = requests.get(f"{BASE_URL}/votes/my-votes", headers=headers)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            votes = response.json()
            print(f"User has {len(votes)} votes:")
            for vote in votes:
                print(f"  - Restaurant ID: {vote['restaurant_id']}, Points: {vote['points']}, Date: {vote['date']}")
        
        # Test vote status
        print("\n4. Checking vote status...")
        response = requests.get(f"{BASE_URL}/users/1/vote-status", headers=headers)
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            status = response.json()
            print(f"Votes remaining today: {status['votes_remaining_today']}")
            print(f"Daily votes used: {status['daily_votes_used']}")
        else:
            print(f"Error: {response.json()}")
    
    else:
        print(f"❌ Failed to get restaurants: {response.json()}")

if __name__ == "__main__":
    test_voting()
