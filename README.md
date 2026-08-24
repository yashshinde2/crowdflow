# CrowdFlow AI - Production Backend

Complete crowd simulation, prediction, and optimization system for large events.

## Architecture Overview -

```
┌─────────────┐
│ Frontend    │  Next.js 16.3 - Real-time visualization
│ (3000)      │
└──────┬──────┘
       │ HTTP/WebSocket
       ▼
┌─────────────────────────────────┐
│ Backend - FastAPI (8000)        │
├─────────────────────────────────┤
│ API Routes (events, simulation) │
│ Services (business logic)       │
│ Simulation Engines              │
│ - Venue Graph (NetworkX)        │
│ - Agent Movement                │
│ - Density/Flow Metrics          │
│ - Prediction Engine             │
│ - Routing Engine                │
│ - Optimization Engine           │
│ - Risk Detection                │
│ - Perception System             │
└──────┬──────────────────────────┘
       │ SQL
       ▼
┌──────────────────┐
│ PostgreSQL (DB)  │
├──────────────────┤
│ Events           │
│ Venues/Nodes     │
│ Cameras          │
│ Simulation State │
└──────────────────┘
```

## Features

✅ **Real-Time Crowd Simulation**
- Agent-based modeling with 5000+ agents
- Physics-based movement along venue graph
- Realistic density and flow calculations
- Dynamic congestion factors

✅ **Intelligent Predictions**
- Forward simulation for 5/10/15 minute horizons
- Bottleneck probability forecasting
- Risk level assessment
- Confidence scoring

✅ **Smart Routing**
- Multi-objective pathfinding (fastest/safest/balanced)
- Dynamic cost weighting
- Emergency evacuation routing
- Real-time route adaptation

✅ **Scenario Optimization**
- Compare intervention strategies
- Simulate gate redirections
- Corridor capacity adjustments
- Peak flow management

✅ **Camera Integration**
- Real-time crowd counting
- Density measurement
- Status monitoring
- Observation history

✅ **Analytics Dashboard**
- Historical density trends
- Flow rate tracking
- Bottleneck history
- Prediction accuracy metrics

## Setup

### Prerequisites
- Python 3.11+
- PostgreSQL 14+
- Docker & Docker Compose (optional)

### Local Development

1. **Install dependencies**
```bash
cd backend
pip install -r requirements.txt
```

2. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Initialize database**
```bash
python scripts/seed_database.py
```

4. **Start backend**
```bash
python -m uvicorn app.main:app --reload
```

Backend available at: `http://localhost:8000`
API docs at: `http://localhost:8000/docs`

### Docker Deployment

```bash
docker-compose up -d
```

All services start automatically with proper networking and health checks.

## API Documentation

### Events
- `POST /api/events/` - Create event
- `GET /api/events/` - List events
- `GET /api/events/{id}` - Get event details
- `PUT /api/events/{id}/status` - Update status

### Simulation
- `POST /api/simulation/start` - Start simulation
- `POST /api/simulation/pause` - Pause
- `POST /api/simulation/resume` - Resume
- `POST /api/simulation/step` - Advance one timestep
- `GET /api/simulation/state` - Get current state

### Predictions
- `GET /api/predictions/` - List active predictions
- `GET /api/predictions/bottlenecks` - Predicted bottlenecks
- `GET /api/predictions/timeline` - Time-based forecast

### Crowd Monitoring
- `GET /api/crowd/metrics` - Current metrics
- `GET /api/crowd/{event_id}/zones` - Zone metrics
- `GET /api/crowd/{event_id}/flow` - Flow analysis

### Routing
- `POST /api/routing/calculate` - Calculate routes
- `POST /api/routing/recommend` - Get recommended route

### Analytics
- `GET /api/analytics/overview` - Analytics overview
- `GET /api/analytics/density` - Density history
- `GET /api/analytics/bottlenecks` - Bottleneck events

### Scenarios
- `POST /api/scenarios/create` - Create scenario
- `POST /api/scenarios/run` - Run simulation
- `POST /api/scenarios/compare` - Compare multiple scenarios
- `POST /api/scenarios/interventions/simulate` - Simulate intervention

## Data Models

### Event
```python
Event(
    id: str,
    name: str,
    venue_id: str,
    status: str,  # planning, active, paused, completed
    expected_capacity: int,
    expected_arrival_rate: float,
    start_time: datetime,
    end_time: datetime
)
```

### Venue Structure
- **Nodes**: Entry/exit points, junctions, zones, emergency exits
- **Edges**: Pathways with capacity, length, travel time
- **Zones**: Geographic areas with capacity limits
- **Cameras**: Observation points with real-time feeds

### Simulation State
- Agents: Position, destination, speed, group membership
- Edge States: Population, density, flow rate, risk score
- Zone States: Population, inflow/outflow, risk
- Metrics: Historical density, bottleneck events

## Engine Design

### Venue Graph (NetworkX)
- Directed multigraph representation of venue topology
- Dijkstra pathfinding with optional edge blocking
- K-shortest paths for route alternatives
- Dynamic capacity constraints

### Agent Model
- Behavioral profiles: NORMAL, FAST, SLOW, CROWD_AVERSE, GROUP
- State machine: SPAWNED → MOVING → WAITING → AT_DESTINATION → EXITED
- Dynamic speed based on congestion factor
- Route following with waypoint progression

### Simulation Engine
- 0.5s timestep (configurable)
- Per-timestep: move agents → calculate metrics → detect bottlenecks → spawn new agents
- Congestion factor: density-based speed multiplier (1.0 to 0.1)
- State cloning support for predictions/what-if scenarios

### Prediction Engine
- Forward simulation using cloned state
- Bottleneck detection at multiple horizons (5, 10, 15 min)
- Confidence calculation from bottleneck probabilities
- Risk level: LOW/MEDIUM/HIGH/CRITICAL

### Routing Engine
- Multiple pathfinding objectives: fastest, safest, balanced
- Dynamic cost weights: travel_time, congestion, density, risk, bottleneck
- Route scoring and ranking
- Emergency evacuation modes

### Optimization Engine
- Scenario-based analysis
- Intervention simulation (gate redirection, corridor closure)
- Peak metrics extraction
- Improvement percentage calculation
- Recommendation generation

## Configuration

Key environment variables in `.env`:

```env
# Database
DATABASE_URL=postgresql://user:pass@localhost/crowdflow_db

# Simulation
SIMULATION_TIMESTEP=0.5
SIMULATION_SEED=42
SIMULATED_AGENTS=5000
ARRIVAL_RATE=184.0

# Density thresholds (people/m²)
DENSITY_LOW_THRESHOLD=1.5
DENSITY_MODERATE_THRESHOLD=2.5
DENSITY_HIGH_THRESHOLD=4.0
DENSITY_CRITICAL_THRESHOLD=5.0

# Prediction
PREDICTION_HORIZON_MINUTES=[5,10,15]

# Perception
USE_MOCK_PERCEPTION=True
HF_MODEL_ID=facebook/detr-resnet50
HF_DEVICE=cpu

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json
```

## Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_venue_graph.py

# Run with coverage
pytest --cov=app --cov=engines
```

## WebSocket Updates (Coming Soon)

Real-time updates via `/ws/simulation` endpoint:
- Crowd state updates (10 Hz)
- Bottleneck alerts
- Intervention confirmations
- Analytics streaming

## Performance Notes

- Simulation: ~5000 agents, ~0.5s timestep = real-time capable
- Prediction: Clone + forward sim takes ~2 seconds for 15-min horizon
- Routing: K-shortest paths for 1000+ node graphs: <100ms
- Database: Connection pooling, async ORM operations

## Development

### Project Structure
```
backend/
├── app/
│   ├── main.py           # FastAPI app + lifespan
│   ├── core/             # Config, logging, dependencies
│   ├── api/routes/       # API endpoints
│   ├── schemas/          # Pydantic models
│   ├── services/         # Business logic
│   └── db/               # Database models
├── engines/              # Core simulation engines
│   ├── venue/            # Graph management
│   ├── agents/           # Agent model
│   ├── simulation/       # Main engine
│   ├── crowd/            # Metrics
│   ├── risk/             # Bottleneck detection
│   ├── routing/          # Pathfinding
│   ├── prediction/       # Forecasting
│   ├── optimization/     # Scenario analysis
│   └── perception/       # Camera integration
├── data/                 # Seed data
├── scripts/              # Initialization
└── tests/                # Test suite
```

### Adding New Features

1. Create engine in `engines/`
2. Create service wrapper in `app/services/`
3. Create API routes in `app/api/routes/`
4. Add tests in `tests/`
5. Update main.py router includes

## Known Limitations & Future Work

- **WebSocket**: Real-time updates in progress
- **Alembic Migrations**: Use direct SQL for now
- **Authentication**: JWT auth planned for v2
- **Caching**: Redis integration for hot data
- **Scaling**: Currently single-process; consider Celery for task queue
- **ML Prediction**: Currently forward simulation; ML-based ML/DL models coming

## Troubleshooting

### Database Connection Error
```bash
# Verify PostgreSQL is running
psql -U crowdflow -d crowdflow_db -c "SELECT 1"

# Reinitialize database
rm -rf postgres_data  # in Docker Compose
python scripts/seed_database.py
```

### Import Errors
```bash
# Ensure Python path is set
export PYTHONPATH=/path/to/backend:$PYTHONPATH

# Reinstall in development mode
pip install -e .
```

### Slow Predictions
- Reduce SIMULATED_AGENTS
- Reduce prediction horizon
- Increase SIMULATION_TIMESTEP

## License

Copyright 2024. All rights reserved.

## Support

See `/docs` endpoint for interactive API documentation.
Contact: support@crowdflow.ai
