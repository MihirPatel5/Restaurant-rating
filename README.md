# Restaurant Voting System

A web application where authenticated users can vote for their favorite restaurants daily. The system enforces unique voting rules where vote weight decreases with repeated votes on the same restaurant. Restaurants compete for daily, weekly, and monthly winners, determined by the number of unique voters.

## Features

### Role-Based Access Control

#### Super Users
- Can add, update, and delete restaurants
- Can read all users
- Can create new super users
- Can vote for restaurants (same as normal users)

#### Normal Users
- Can register and login
- Can vote for their favorite restaurants (3 votes per day)
- Can view their own profile and vote status
- Can view restaurants and leaderboards
- **Cannot** add restaurants
- **Cannot** read all users
- **Cannot** access other users' private information

### User Management
- User registration & login (JWT authentication)
- Profile management
- Track daily votes left

### Restaurant Management
- Add a new restaurant (super users only)
- Delete restaurant (only by the creator/super user)
- List restaurants with total votes

### Voting System
- Each user gets 3 votes per day
- Voting logic:
  - First vote → 1 point
  - Second vote (on same restaurant) → 0.5 points
  - Third vote (on same restaurant) → 0.25 points
  - Fourth and onwards (on same restaurant) → 0.25 points each
- Votes refresh daily (no carry forward)
- Show remaining votes for the user

### Winners & Leaderboards
- Daily Winner → Most unique voters in a single day
- Weekly Winner → Most unique voters across a week
- Monthly Winner → Most unique voters across a month
- Display leaderboard with top restaurants

## Tech Stack

- **Backend**: FastAPI + SQLAlchemy + Pydantic
- **Database**: SQLite (easily configurable for PostgreSQL)
- **Authentication**: JWT with OAuth2 Password Flow

## Project Structure

```
restaurant-voting-system/
├── app/
│   ├── api/                 # API endpoints
│   │   ├── auth.py         # Authentication endpoints
│   │   ├── deps.py         # Dependencies
│   │   ├── restaurants.py  # Restaurant endpoints
│   │   ├── users.py        # User endpoints
│   │   └── votes.py        # Voting endpoints
│   ├── core/               # Core functionality
│   │   ├── config.py       # Configuration settings
│   │   └── security.py     # Security utilities
│   ├── crud/               # Database operations
│   │   ├── restaurant.py   # Restaurant CRUD
│   │   ├── user.py         # User CRUD
│   │   └── vote.py         # Vote CRUD
│   ├── db/                 # Database configuration
│   │   └── database.py     # Database setup
│   ├── models/             # SQLAlchemy models
│   │   ├── restaurant.py   # Restaurant model
│   │   ├── user.py         # User model
│   │   └── vote.py         # Vote model
│   ├── schemas/            # Pydantic schemas
│   │   ├── restaurant.py   # Restaurant schemas
│   │   ├── user.py         # User schemas
│   │   └── vote.py         # Vote schemas
│   └── main.py             # FastAPI application
├── requirements.txt         # Python dependencies
├── run.py                 # Application runner
└── README.md              # This file
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone <repository-url>
cd restaurant-voting-system
```

### 2. Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python run.py
```

The API will be available at `http://localhost:8000`

### 5. Access API Documentation

- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## API Endpoints

### Authentication
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Login user and get access token
- `GET /auth/me` - Get current user info

### Users
- `GET /users/` - List all users
- `GET /users/{user_id}` - Get user by ID
- `PUT /users/{user_id}` - Update user profile
- `GET /users/{user_id}/vote-status` - Get user's voting status

### Restaurants
- `POST /restaurants/` - Create a new restaurant
- `GET /restaurants/` - List all restaurants
- `GET /restaurants/my-restaurants` - List current user's restaurants
- `GET /restaurants/{restaurant_id}` - Get restaurant by ID
- `PUT /restaurants/{restaurant_id}` - Update restaurant
- `DELETE /restaurants/{restaurant_id}` - Delete restaurant
- `GET /restaurants/leaderboard/{period}` - Get leaderboard (daily/weekly/monthly)

### Votes
- `POST /votes/` - Cast a vote
- `GET /votes/my-votes` - Get current user's votes
- `GET /votes/restaurant/{restaurant_id}` - Get votes for a restaurant
- `GET /votes/summary/daily` - Get daily vote summary
- `GET /votes/winners/{period}` - Get winner for period (daily/weekly/monthly)

## Usage Examples

### Register a User

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword"
  }'
```

### Login

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john_doe&password=securepassword"
```

### Create a Restaurant

```bash
curl -X POST "http://localhost:8000/restaurants/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Amazing Restaurant",
    "description": "Best food in town",
    "address": "123 Main St"
  }'
```

### Cast a Vote

```bash
curl -X POST "http://localhost:8000/votes/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "restaurant_id": 1
  }'
```

## Configuration

The application can be configured using environment variables or a `.env` file:

```env
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=sqlite:///./restaurant_voting.db
MAX_VOTES_PER_DAY=3
FIRST_VOTE_POINTS=1.0
SECOND_VOTE_POINTS=0.5
THIRD_PLUS_VOTE_POINTS=0.25
```

## Database

The application uses SQLite by default, which creates a `restaurant_voting.db` file in the project root. To use PostgreSQL, update the `DATABASE_URL` in your configuration:

```env
DATABASE_URL=postgresql://username:password@localhost/dbname
```

## Development

### Running in Development Mode

```bash
python run.py
```

The application will automatically reload when code changes are detected.

### Database Migrations

For production deployments, you may want to use Alembic for database migrations:

```bash
# Initialize migrations (first time only)
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial migration"

# Apply migrations
alembic upgrade head
```

## License

This project is licensed under the MIT License.
