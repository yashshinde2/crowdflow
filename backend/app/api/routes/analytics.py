"""Analytics API endpoints."""

from fastapi import APIRouter

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/overview")
async def analytics_overview(event_id: str):
    """Get analytics overview."""
    return {
        "event_id": event_id,
        "current_crowd": 48392,
        "current_risk": "high",
        "active_bottlenecks": 2,
        "average_density": 2.7,
        "predicted_bottleneck": "North Corridor @ +12 min",
        "recommendation": "Open Gate 3 + redirect 32% traffic",
    }


@router.get("/density")
async def analytics_density_history(event_id: str):
    """Get density history."""
    return {
        "event_id": event_id,
        "history": [
            {"time_minutes": 0, "density": 1.2, "zone": "grandstand_a"},
            {"time_minutes": 5, "density": 1.8, "zone": "grandstand_a"},
            {"time_minutes": 10, "density": 2.3, "zone": "grandstand_a"},
        ]
    }


@router.get("/flow")
async def analytics_flow_history(event_id: str):
    """Get flow history."""
    return {
        "event_id": event_id,
        "history": [
            {"time_minutes": 0, "inflow": 120.0, "outflow": 10.0},
            {"time_minutes": 5, "inflow": 156.0, "outflow": 25.0},
            {"time_minutes": 10, "inflow": 142.0, "outflow": 40.0},
        ]
    }


@router.get("/bottlenecks")
async def analytics_bottleneck_history(event_id: str):
    """Get bottleneck history."""
    return {
        "event_id": event_id,
        "bottlenecks": [
            {"time_minutes": 8, "location": "north_corridor", "severity": "high"},
            {"time_minutes": 12, "location": "grandstand_a", "severity": "medium"},
        ]
    }


@router.get("/prediction-accuracy")
async def analytics_prediction_accuracy(event_id: str):
    """Get prediction accuracy metrics."""
    return {
        "event_id": event_id,
        "accuracy_metrics": {
            "bottleneck_detection": 0.87,
            "density_forecast": 0.82,
            "risk_prediction": 0.91,
            "overall": 0.87,
        }
    }
