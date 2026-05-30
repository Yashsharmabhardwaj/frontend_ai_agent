# F1 Ultra Luxury Backend

Premium Formula 1 experience backend with real-time WebSocket support, built with FastAPI.

## Features

- **JWT Authentication** - Secure token-based auth with refresh tokens
- **Real-time WebSocket** - Live race telemetry and position updates via Redis pub/sub
- **RESTful API** - Full CRUD for cars, drivers, races, and telemetry
- **PostgreSQL** - Async SQLAlchemy 2.0 with migrations via Alembic
- **Redis Caching** - Pub/sub for WebSocket scaling across instances
- **S3 Storage** - File uploads for 3D models and images
- **Docker Ready** - Multi-stage Dockerfile with docker-compose

## Quick Start

### Prerequisites

- Docker & Docker Compose
- Or: Python 3.11+, PostgreSQL 15, Redis 7

### Docker Setup


# Clone and enter directory
cd f1ultra-backend

# Copy environment file
cp .env.example .env

# Start services
docker-compose up -d

# Run migrations
docker-compose exec api alembic upgrade head

# API available at http://localhost:8000

### Local Development


# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup database
createdb f1ultra
cp .env.example .env
# Edit .env with your database URL

# Run migrations
alembic upgrade head

# Seed data (optional)
python -m scripts.seed

# Start server
uvicorn app.main:app --reload --port 8000

## API Documentation

- Swagger UI: http://localhost:8000/docs (dev only)
- ReDoc: http://localhost:8000/redoc (dev only)

## WebSocket

Connect to `ws://localhost:8000/ws?token=YOUR_JWT`


const ws = new WebSocket('ws://localhost:8000/ws?token=eyJhbG...');

ws.onopen = () => {
  ws.send(JSON.stringify({
    action: 'subscribe',
    channel: 'race:live'
  }));
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  // Handle race updates, telemetry, position changes
};

## Testing


# Run tests
pytest

# With coverage
pytest --cov=app --cov-report=html

## Project Structure


app/
├── core/           # Config, database, exceptions, logging, redis
├── models/         # SQLAlchemy models
├── schemas/        # Pydantic request/response schemas
├── services/       # Business logic (auth, storage, WebSocket)
├── routers/        # FastAPI route handlers
├── middleware/     # CORS, logging, rate limiting
└── main.py         # App factory

alembic/            # Database migrations
tests/              # pytest test suite

## Environment Variables

See `.env.example` for all required variables.

## Deployment

### Production Checklist

- [ ] Change `SECRET_KEY` to cryptographically secure random string
- [ ] Set `ENVIRONMENT=production`
- [ ] Configure `BACKEND_CORS_ORIGINS` with actual frontend domains
- [ ] Setup AWS credentials for S3
- [ ] Use managed PostgreSQL and Redis
- [ ] Enable HTTPS/WSS
- [ ] Configure log aggregation
- [ ] Setup monitoring (health checks, metrics)

### Kubernetes


# See k8s/ directory for manifests
kubectl apply -f k8s/

## License

Private - F1 Ultra Luxury Motorsport Experience

## API Contract

Base URL: `http://localhost:8000`

### Authentication


POST /api/auth/register
  Description: Create new user account
  Body: { email: string, password: string (min 8), name: string, team?: string }
  Response: { success: true, user: User, tokens: { access_token, refresh_token, token_type, expires_in } }
  Status: 201 Created, 409 Conflict (duplicate email)

POST /api/auth/login
  Description: Authenticate and receive tokens
  Body: { email: string, password: string }
  Response: { success: true, user: User, tokens: { access_token, refresh_token, token_type, expires_in } }
  Status: 200 OK, 401 Unauthorized

POST /api/auth/refresh
  Description: Refresh access token
  Body: { refresh_token: string }
  Response: { access_token, refresh_token, token_type, expires_in }
  Status: 200 OK, 401 Unauthorized

POST /api/auth/logout
  Description: Log out (client discards tokens)
  Auth: Bearer required
  Response: 204 No Content

GET /api/auth/me
  Description: Get current user profile
  Auth: Bearer required
  Response: User
  Status: 200 OK, 401 Unauthorized

POST /api/auth/change-password
  Description: Change password (requires current password)
  Auth: Bearer required
  Body: { current_password: string, new_password: string (min 8) }
  Response: 204 No Content
  Status: 204, 401 Unauthorized

### Users


GET /api/users/me
  Description: Get detailed profile with stats
  Auth: Bearer required
  Response: UserProfile (includes favorite_team, stats)

PATCH /api/users/me
  Description: Update current user profile
  Auth: Bearer required
  Body: { name?: string, team?: string, avatar_url?: string }
  Response: User

GET /api/users/{user_id}
  Description: Get user by ID
  Auth: Bearer required
  Response: User

GET /api/users/
  Description: List all users (admin only)
  Auth: Bearer required, superuser
  Query: ?page=1&limit=20&team=string
  Response: PaginatedResponse<User>

### F1 Cars


GET /api/cars/
  Description: List F1 cars with filtering
  Query: ?page=1&limit=20&team=string&year=2024&active_only=true
  Response: PaginatedResponse<Car>

GET /api/cars/featured
  Description: Get featured cars for hero section
  Query: ?limit=3
  Response: { success: true, data: Car[], message: string }

GET /api/cars/{car_id}
  Description: Get single car with full specs
  Response: Car

GET /api/cars/{car_id}/stats
  Description: Get calculated performance stats
  Response: CarStats { top_speed, horsepower, acceleration_0_100, downforce, aerodynamics, weight_power_ratio }

POST /api/cars/{car_id}/customize
  Description: Preview color customization (not persisted)
  Auth: Bearer required
  Body: { primary_color: "#RRGGBB", secondary_color: "#RRGGBB", accent_color?: "#RRGGBB" }
  Response: Car with customized colors

POST /api/cars/
  Description: Create new car (admin only)
  Auth: Bearer required, superuser
  Body: CarCreate
  Response: Car
  Status: 201 Created

PATCH /api/cars/{car_id}
  Description: Update car (admin only)
  Auth: Bearer required, superuser
  Body: CarUpdate
  Response: Car

POST /api/cars/{car_id}/upload
  Description: Upload 3D model or image
  Auth: Bearer required, superuser
  Query: ?file_type=model|thumbnail|gallery
  Body: multipart/form-data (file)
  Response: { success: true, data: { url, type }, message: string }

### Drivers


GET /api/drivers/
  Description: List F1 drivers
  Query: ?page=1&limit=20&team=string&nationality=string&active_only=true
  Response: PaginatedResponse<Driver>

GET /api/drivers/featured
  Description: Get featured drivers for showcase
  Query: ?limit=4
  Response: { success: true, data: Driver[], message: string }

GET /api/drivers/{driver_id}
  Description: Get driver with career stats
  Response: Driver

GET /api/drivers/{driver_id}/stats
  Description: Get detailed career statistics
  Response: DriverStats { championships, race_wins, podiums, pole_positions, fastest_laps, races_entered?, points_scored?, seasons_active? }

POST /api/drivers/
  Description: Create driver (admin only)
  Auth: Bearer required, superuser
  Body: DriverCreate
  Response: Driver
  Status: 201 Created

PATCH /api/drivers/{driver_id}
  Description: Update driver (admin only)
  Auth: Bearer required, superuser
  Body: DriverUpdate
  Response: Driver

POST /api/drivers/{driver_id}/upload
  Description: Upload portrait or helmet image
  Auth: Bearer required, superuser
  Query: ?media_type=portrait|helmet
  Body: multipart/form-data (file)
  Response: { success: true, data: { url, type }, message: string }

### Races


GET /api/races/
  Description: List races with filtering
  Query: ?page=1&limit=20&season=2024&status=upcoming|live|completed|cancelled
  Response: PaginatedResponse<Race>

GET /api/races/schedule
  Description: Get current race schedule
  Response: RaceSchedule { current_round, total_rounds, next_race: Race|null, upcoming_races: Race[] }

GET /api/races/live
  Description: Get currently live race
  Response: { success: true, data: Race|null, message: string }

GET /api/races/{race_id}
  Description: Get race details
  Response: Race

GET /api/races/{race_id}/results
  Description: Get race results with driver info
  Response: PaginatedResponse<RaceResult>

POST /api/races/
  Description: Create race (admin only)
  Auth: Bearer required, superuser
  Body: RaceCreate
  Response: Race
  Status: 201 Created

PATCH /api/races/{race_id}
  Description: Update race (admin only)
  Auth: Bearer required, superuser
  Body: RaceUpdate
  Response: Race

POST /api/races/{race_id}/results
  Description: Add driver result (admin only)
  Auth: Bearer required, superuser
  Body: RaceResultCreate
  Response: RaceResult
  Status: 201 Created

### Telemetry


GET /api/telemetry/live
  Description: Get current live timing/positions
  Query: ?race_id=uuid
  Response: { success: true, data: LiveTiming[] }

GET /api/telemetry/race/{race_id}/driver/{driver_id}
  Description: Get telemetry dashboard for driver
  Response: TelemetryDashboard { driver_id, driver_name, current_lap, best_lap_time, last_lap_time, sector_times[], speed_history[], drs_activations, tire_wear?, fuel_remaining? }

GET /api/telemetry/race/{race_id}
  Description: Get all telemetry for race
  Query: ?driver_id=uuid&lap=number&page=1&limit=50
  Response: PaginatedResponse<Telemetry>

POST /api/telemetry/
  Description: Create telemetry data point (race control)
  Auth: Bearer required, superuser
  Body: TelemetryCreate
  Response: Telemetry
  Status: 201 Created

### WebSocket


WS /ws?token=JWT
  Description: Real-time connection for live updates
  
  Messages (Client → Server):
    { action: "subscribe", channel: "race:{race_id}" | "global" | "user:{user_id}" }
    { action: "unsubscribe", channel: string }
    { action: "ping" }
  
  Messages (Server → Client):
    { type: "race_update", channel: string, payload: RaceUpdatePayload, timestamp: ISO8601 }
    { type: "position_change", channel: string, payload: PositionChangePayload, timestamp: ISO8601 }
    { type: "telemetry", channel: string, payload: TelemetryStreamPayload, timestamp: ISO8601 }
    { type: "system", message: string }
    { type: "pong" }
    { type: "error", message: string }

POST /ws/broadcast
  Description: Broadcast message to WebSocket channel (admin)
  Auth: Bearer required
  Body: { channel: string, message: object }
  Response: { success: true, channel: string }

### Health


GET /health
  Response: { status: "healthy", service: string, version: string }

GET /
  Response: { name: string, version: string, docs: string|null }

### Types


// User
type User = {
  id: string;           // UUID
  email: string;
  name: string;
  team: string | null;
  role: "fan" | "admin";
  avatar_url: string | null;
  is_active: boolean;
  created_at: string;   // ISO8601
  updated_at: string;   // ISO8601
};

// Car
type Car = {
  id: string;
  name: string;
  team: string;
  model_year: number;
  engine: string;
  horsepower: number;
  top_speed_kmh: number;
  weight_kg: number;
  aerodynamics_score: number;  // 0-10
  downforce_kg: number;
  zero_to_100_ms: number;      // milliseconds
  primary_color: string;       // #RRGGBB
  secondary_color: string;     // #RRGGBB
  model_url: string | null;
  thumbnail_url: string | null;
  gallery_urls: string[] | null;
  specs: Record<string, any> | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

// Driver
type Driver = {
  id: string;
  name: string;
  number: number;      // 1-99
  team: string;
  nationality: string;
  birth_date: string | null;
  portrait_url: string | null;
  helmet_url: string | null;
  bio: string | null;
  stats: Record<string, any> | null;
  championships: number;
  race_wins: number;
  podiums: number;
  pole_positions: number;
  fastest_laps: number;
  is_active: boolean;
  created_at: string;
  updated_at: string;
};

// Race
type Race = {
  id: string;
  name: string;
  circuit_name: string;
  country: string;
  round_number: number;
  season_year: number;
  date: string;        // ISO8601
  track_length_km: number;
  laps: number;
  lap_record_time: string | null;
  lap_record_holder_id: string | null;
  lap_record_holder_name: string | null;
  weather_conditions: string | null;
  track_map_url: string | null;
  status: "upcoming" | "live" | "completed" | "cancelled";
  broadcast_url: string | null;
  highlights_urls: string[] | null;
  created_at: string;
  updated_at: string;
};

// RaceResult
type RaceResult = {
  id: string;
  race_id: string;
  driver_id: string;
  driver_name: string | null;
  driver_number: number | null;
  team: string | null;
  position: number;
  grid_position: number;
  points: number;
  time: string | null;
  laps_completed: number;
  fastest_lap_time: string | null;
  fastest_lap_number: number | null;
  pit_stops: number;
  status: string;
  created_at: string;
};

// Telemetry
type Telemetry = {
  id: string;
  race_id: string;
  driver_id: string;
  lap_number: number;
  sector_1_time: number | null;
  sector_2_time: number | null;
  sector_3_time: number | null;
  speed_trap_kmh: number | null;
  drs_active: boolean;
  tire_compound: string | null;
  tire_age_laps: number | null;
  fuel_load_kg: number | null;
  ers_deployed: number | null;
  timestamp: string;
  created_at: string;
};

// PaginatedResponse<T>
type PaginatedResponse<T> = {
  items: T[];
  total: number;
  page: number;
  limit: number;
  pages: number;
};

// APIResponse<T>
type APIResponse<T> = {
  success: boolean;
  data: T | null;
  message: string | null;
};
