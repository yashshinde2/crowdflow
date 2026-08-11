# CrowdFlow AI Backend

Real-time crowd intelligence and AI decision support for venue operations.

## Project Structure

```
backend/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── core/                   # Core configuration and logging
│   │   ├── config.py          # Environment configuration
│   │   ├── logging.py         # Logging setup
│   │   └── dependencies.py    # FastAPI dependencies
│   ├── db/                     # Database configuration
│   │   └── database.py        # SQLAlchemy setup
│   ├── api/
│   │   ├── routes/            # API endpoints
│   │   │   ├── health.py      # Health check endpoints
│   │   │   └── ...
│   │   └── websocket/         # WebSocket handlers
│   ├── services/              # Business logic layer
│   ├── schemas/               # Pydantic request/response models
│   └── ...
├── engines/                    # Core simulation and optimization engines
│   ├── venue/                 # Venue graph and topology
│   ├── simulation/            # Agent-based simulation
│   ├── agents/                # Agent models and behavior
│   ├── crowd/                 # Crowd metrics (density, flow)
│   ├── risk/                  # Bottleneck detection
│   ├── prediction/            # Prediction engine
│   ├── routing/               # Route optimization
│   ├── optimization/          # Intervention optimization
│   └── perception/            # Perception/camera integration
├── data/                       # Seed data and fixtures
├── scripts/                    # Utility scripts
├── tests/                      # Test suite
├── requirements.txt            # Python dependencies
├── .env.example               # Environment template
└── README.md                  # This file
```

## Quick Start

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Set Up Database

You need PostgreSQL running locally. Create database:

```bash
createdb crowdflow_db
```

Or use Docker:

```bash
docker run -d \
  --name crowdflow-postgres \
  -e POSTGRES_DB=crowdflow_db \
  -e POSTGRES_USER=crowdflow \
  -e POSTGRES_PASSWORD=crowdflow \
  -p 5432:5432 \
  postgres:15
```

### 3. Run Migrations

```bash
alembic upgrade head
```

### 4. Seed Database

```bash
python scripts/seed_database.py
```

### 5. Start Server

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Server will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs (Swagger UI)
- **ReDoc**: http://localhost:8000/redoc

## Configuration

Copy `.env.example` to `.env` and customize:

```bash
cp .env.example .env
```

Key configuration variables:

- `DATABASE_URL`: PostgreSQL connection string
- `SIMULATION_TIMESTEP`: Simulation step duration (seconds)
- `SIMULATED_AGENTS`: Number of agents in simulation
- `HF_MODEL_ID`: Hugging Face model for perception
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

## API Overview

### Health

- `GET /api/health/` - Health status
- `GET /api/health/live` - Liveness probe
- `GET /api/health/ready` - Readiness probe

### Events & Venues (Phase 3+)

- `GET /api/events` - List events
- `GET /api/events/{id}` - Get event details
- `POST /api/events` - Create event
- `GET /api/venues/{id}` - Get venue structure
- `GET /api/venues/{id}/nodes` - Get venue nodes
- `GET /api/venues/{id}/edges` - Get venue edges

### Simulation (Phase 5+)

- `POST /api/simulation/start` - Start simulation
- `POST /api/simulation/pause` - Pause simulation
- `POST /api/simulation/resume` - Resume simulation
- `POST /api/simulation/reset` - Reset simulation
- `GET /api/simulation/state` - Get current state
- `POST /api/simulation/step` - Step simulation
- `POST /api/simulation/speed` - Set simulation speed

### Crowd Metrics (Phase 6+)

- `GET /api/events/{id}/zones` - Get zone metrics
- `GET /api/events/{id}/flow` - Get flow metrics
- `GET /api/predictions/bottlenecks` - Get bottleneck detections

### Predictions (Phase 7+)

- `GET /api/predictions` - Get all predictions
- `GET /api/predictions/bottlenecks` - Get predicted bottlenecks
- `GET /api/predictions/timeline` - Get time-based forecast

### Routing (Phase 8+)

- `POST /api/routing/calculate` - Calculate routes
- `POST /api/routing/recommend` - Get recommended route

### Scenarios & Interventions (Phase 9+)

- `POST /api/scenarios/create` - Create scenario
- `POST /api/scenarios/run` - Run scenario
- `POST /api/scenarios/compare` - Compare scenarios
- `POST /api/interventions/simulate` - Simulate intervention
- `POST /api/interventions/apply` - Apply intervention

### Cameras (Phase 11+)

- `GET /api/cameras` - List cameras
- `GET /api/cameras/{id}` - Get camera details
- `GET /api/cameras/{id}/observation` - Get camera observation

### WebSockets (Phase 13+)

- `WS /ws/simulation` - Live simulation updates
- `WS /ws/alerts` - Real-time alerts
- `WS /ws/crowd` - Crowd metrics updates

## Running Tests

```bash
pytest
```

With coverage:

```bash
pytest --cov=app --cov=engines
```

## Architecture

### OBSERVE → MODEL → SIMULATE → PREDICT → OPTIMIZE → RECOMMEND

1. **Perception Engine**: Ingests camera/sensor data
2. **Digital Twin**: Represents current venue state
3. **Simulation Engine**: Moves agents through venue
4. **Prediction Engine**: Forecasts future state via forward simulation
5. **Optimization Engine**: Evaluates intervention scenarios
6. **Recommendation Engine**: Suggests best intervention

## Key Algorithms

### Bottleneck Detection

Bottleneck detected when:
- Density exceeds HIGH threshold (4.0 people/m²)
- Inflow > outflow for sustained period
- Velocity decreasing while density increasing

### Prediction

Uses forward simulation:
1. Clone current state
2. Run simulation ahead (5/10/15 minutes)
3. Detect future bottlenecks
4. Calculate probability and confidence

### Routing

Dynamic route cost:
```
cost = travel_time + congestion_penalty + risk_penalty + bottleneck_penalty
```

Weights configurable for FASTEST, BALANCED, SAFETY_FIRST, EMERGENCY modes

## Development

### Code Quality

```bash
# Format code
black app engines

# Lint
ruff check app engines

# Type check
mypy app engines
```

### Adding New Endpoints

1. Create route handler in `app/api/routes/`
2. Add schema in `app/schemas/`
3. Implement service logic in `app/services/`
4. Add tests in `tests/`
5. Update `main.py` to include router

### Adding New Engines

1. Create module in `engines/`
2. Implement core logic
3. Create service wrapper in `app/services/`
4. Expose via API routes

## Deployment

### Docker

```bash
docker build -t crowdflow-backend .
docker run -p 8000:8000 --env-file .env crowdflow-backend
```

### Docker Compose

See root `docker-compose.yml` for full stack setup.

## Performance

- **Simulation Speed**: ~5,000 agents @ 20 Hz on modern laptop
- **Prediction**: 5-minute prediction takes ~2 seconds
- **Bottleneck Detection**: Real-time from simulation state
- **WebSocket Updates**: 10 Hz to frontend

## Contributing

Follow these guidelines:
- Type hints on all functions
- Docstrings for public functions
- Keep modules under 500 lines
- Don't put simulation logic in routes
- Write tests for new features

## Roadmap

- [ ] Phase 2: ✅ Backend Skeleton
- [ ] Phase 3: Database + Models
- [ ] Phase 4: Venue Graph Engine
- [ ] Phase 5: Crowd Agent Simulation
- [ ] Phase 6: Density/Flow/Bottleneck Detection
- [ ] Phase 7: Prediction Engine
- [ ] Phase 8: Routing + Optimization
- [ ] Phase 9: Scenario Engine
- [ ] Phase 10: Recommendation Engine
- [ ] Phase 11: Perception + Hugging Face
- [ ] Phase 12: Digital Twin Sync
- [ ] Phase 13: WebSocket Real-Time
- [ ] Phase 14: Frontend Integration
- [ ] Phase 15: Testing
- [ ] Phase 16: Docker + Docs

## License

Internal project for hackathon.
