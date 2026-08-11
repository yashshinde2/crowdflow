"""Pydantic schemas for API requests/responses."""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime


# Event Schemas
class EventCreate(BaseModel):
    """Create event request."""
    name: str
    description: Optional[str] = None
    venue_id: str
    start_time: datetime
    end_time: datetime
    expected_capacity: int = 50000
    expected_arrival_rate: float = 184.0


class EventResponse(BaseModel):
    """Event response."""
    id: str
    name: str
    description: Optional[str]
    venue_id: str
    status: str
    expected_capacity: int
    expected_arrival_rate: float
    start_time: datetime
    end_time: datetime

    class Config:
        from_attributes = True


# Bottleneck Schemas
class BottleneckResponse(BaseModel):
    """Bottleneck response."""
    id: str
    location_id: str
    location_name: str
    location_type: str
    current_density: float
    capacity: float
    population: int
    inflow: float
    outflow: float
    accumulation_rate: float
    severity: str
    risk_score: float
    probability: float
    confidence: float
    time_to_critical_seconds: Optional[float]
    reasons: List[str]
    timestamp: float


# Zone State Schemas
class ZoneStateResponse(BaseModel):
    """Zone state response."""
    zone_id: str
    population: int
    density: float
    inflow: float
    outflow: float
    risk_score: float


# Simulation Schemas
class SimulationStartRequest(BaseModel):
    """Start simulation request."""
    event_id: str
    agent_count: int = 5000
    arrival_rate: float = 184.0


class SimulationStateResponse(BaseModel):
    """Simulation state response."""
    event_id: str
    venue_id: str
    current_time: float
    simulation_time_seconds: int
    total_agents: int
    active_agents: int
    total_spawned: int
    total_exited: int
    paused: bool
    running: bool


# Prediction Schemas
class PredictionResponse(BaseModel):
    """Prediction response."""
    horizon_minutes: int
    predicted_time: float
    population: int
    density: float
    predicted_bottlenecks: List[BottleneckResponse]
    confidence: float
    risk_level: str


# Route Schemas
class RouteResponse(BaseModel):
    """Route option response."""
    id: str
    path: List[str]
    distance: float
    travel_time: float
    current_density: float
    max_density: float
    risk_score: float
    safety_score: float
    score: float


# Camera Schemas
class CameraObservationResponse(BaseModel):
    """Camera observation response."""
    camera_id: str
    people_count: int
    density: float
    confidence: float
    zone_id: Optional[str]
    timestamp: datetime


class CameraStatusResponse(BaseModel):
    """Camera status response."""
    id: str
    name: str
    description: Optional[str]
    zone_id: Optional[str]
    status: str
    last_people_count: int
    last_density: float
    last_confidence: float
    last_observation_time: Optional[datetime]

    class Config:
        from_attributes = True


# Scenario Schemas
class ScenarioResult(BaseModel):
    """Scenario result response."""
    scenario_name: str
    description: str
    peak_population: int
    peak_density: float
    average_density: float
    average_travel_time: float
    evacuation_time: float
    critical_zones: int
    total_risk_score: float
    max_bottleneck_risk: float
    improvement_percentage: float


# Analytics Schemas
class AnalyticsOverviewResponse(BaseModel):
    """Analytics overview response."""
    event_id: str
    current_crowd: int
    current_risk: str
    active_bottlenecks: int
    average_density: float
    predicted_bottleneck: Optional[str]
    recommendation: Optional[str]


# Health Check Schemas
class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    service: str
    database: str
