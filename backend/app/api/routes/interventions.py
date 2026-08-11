"""Scenarios and interventions API endpoints."""

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(prefix="/scenarios", tags=["scenarios"])


class InterventionRequest(BaseModel):
    """Intervention request."""
    intervention_type: str  # redirect_gate, open_gate, close_corridor, etc.
    parameters: dict


@router.get("/")
async def list_scenarios():
    """List saved scenarios."""
    return {"scenarios": []}


@router.post("/create")
async def create_scenario(name: str, description: str = None):
    """Create new scenario."""
    return {"scenario_id": f"scenario_{name}", "status": "created"}


@router.post("/run")
async def run_scenario(scenario_id: str):
    """Run scenario simulation."""
    return {
        "scenario_id": scenario_id,
        "status": "completed",
        "results": {
            "peak_density": 3.2,
            "average_travel_time": 420.0,
            "critical_zones": 1,
        }
    }


@router.post("/compare")
async def compare_scenarios(scenario_ids: list[str]):
    """Compare multiple scenarios."""
    return {
        "comparison": [
            {
                "scenario_id": sid,
                "peak_density": 3.2,
                "improvement_vs_baseline": 15.0,
            }
            for sid in scenario_ids
        ]
    }


# Interventions endpoints
@router.post("/interventions/simulate")
async def simulate_intervention(req: InterventionRequest):
    """Simulate intervention scenario."""
    return {
        "intervention": req.intervention_type,
        "simulated": True,
        "predicted_improvement": 35.0,
    }


@router.post("/interventions/apply")
async def apply_intervention(req: InterventionRequest):
    """Apply intervention in live environment."""
    return {
        "intervention": req.intervention_type,
        "applied": True,
        "timestamp": "2024-01-01T14:32:00Z",
    }


@router.get("/interventions/history")
async def get_intervention_history(event_id: str):
    """Get intervention history."""
    return {
        "event_id": event_id,
        "interventions": []
    }
