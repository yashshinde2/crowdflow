"""Predictions API endpoints."""

from fastapi import APIRouter, HTTPException
from typing import List

from app.schemas.common import PredictionResponse, BottleneckResponse

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.get("/")
async def list_predictions():
    """Get all active predictions."""
    return {
        "predictions": [
            {
                "horizon_minutes": 5,
                "population": 48000,
                "density": 2.3,
                "risk_level": "medium",
            }
        ]
    }


@router.get("/bottlenecks")
async def get_predicted_bottlenecks():
    """Get predicted bottlenecks."""
    return {
        "bottlenecks": [
            {
                "id": "bn_north_corridor",
                "location_name": "North Corridor",
                "predicted_density": 5.1,
                "probability": 0.87,
                "time_to_critical_seconds": 258,
                "severity": "critical",
            }
        ]
    }


@router.get("/timeline")
async def get_prediction_timeline(horizon_minutes: int = 15):
    """Get time-based forecast."""
    return {
        "horizon_minutes": horizon_minutes,
        "timeline": [
            {"time_plus_minutes": 5, "crowd_size": 47000, "density": 2.1},
            {"time_plus_minutes": 10, "crowd_size": 48500, "density": 2.5},
            {"time_plus_minutes": 15, "crowd_size": 50000, "density": 3.1},
        ]
    }
