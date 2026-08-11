"""Simulation control API endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.schemas.common import SimulationStartRequest, SimulationStateResponse

router = APIRouter(prefix="/simulation", tags=["simulation"])

# In-memory simulation state (will be replaced with proper session management)
_active_simulation = None


class SimulationSpeedRequest(BaseModel):
    """Set simulation speed multiplier."""
    multiplier: float


@router.post("/start", response_model=dict)
async def start_simulation(req: SimulationStartRequest):
    """Start new simulation."""
    global _active_simulation
    
    _active_simulation = {
        "event_id": req.event_id,
        "agent_count": req.agent_count,
        "arrival_rate": req.arrival_rate,
        "running": True,
        "paused": False,
    }
    
    return {
        "status": "started",
        "event_id": req.event_id,
        "agent_count": req.agent_count,
    }


@router.post("/pause")
async def pause_simulation():
    """Pause simulation."""
    global _active_simulation
    if not _active_simulation:
        raise HTTPException(status_code=400, detail="No simulation running")
    
    _active_simulation["paused"] = True
    return {"status": "paused"}


@router.post("/resume")
async def resume_simulation():
    """Resume simulation."""
    global _active_simulation
    if not _active_simulation:
        raise HTTPException(status_code=400, detail="No simulation running")
    
    _active_simulation["paused"] = False
    return {"status": "resumed"}


@router.post("/reset")
async def reset_simulation():
    """Reset simulation."""
    global _active_simulation
    _active_simulation = None
    return {"status": "reset"}


@router.post("/step")
async def step_simulation():
    """Advance simulation one timestep."""
    global _active_simulation
    if not _active_simulation:
        raise HTTPException(status_code=400, detail="No simulation running")
    
    return {"status": "stepped"}


@router.get("/state", response_model=dict)
async def get_simulation_state():
    """Get current simulation state."""
    global _active_simulation
    if not _active_simulation:
        raise HTTPException(status_code=400, detail="No simulation running")
    
    return _active_simulation


@router.post("/speed")
async def set_simulation_speed(req: SimulationSpeedRequest):
    """Set simulation speed multiplier."""
    if req.multiplier <= 0:
        raise HTTPException(status_code=400, detail="Speed multiplier must be positive")
    
    return {"status": "speed_updated", "multiplier": req.multiplier}
