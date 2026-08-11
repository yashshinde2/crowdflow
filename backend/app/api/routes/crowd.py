"""Crowd monitoring API endpoints."""

from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/crowd", tags=["crowd"])


@router.get("/metrics")
async def get_crowd_metrics():
    """Get current crowd metrics."""
    return {
        "total_crowd": 48392,
        "density": 2.7,
        "inflow": 156.0,
        "outflow": 42.0,
        "bottlenecks": 2,
        "critical_zones": 1,
    }


@router.get("/{event_id}/zones")
async def get_zone_metrics(event_id: str):
    """Get metrics for all zones."""
    return {
        "zones": [
            {
                "zone_id": "zone-grandstand-a",
                "population": 7200,
                "density": 1.44,
                "inflow": 50.0,
                "outflow": 30.0,
            },
            {
                "zone_id": "zone-grandstand-b",
                "population": 5100,
                "density": 1.275,
                "inflow": 40.0,
                "outflow": 20.0,
            },
        ]
    }


@router.get("/{event_id}/flow")
async def get_flow_metrics(event_id: str):
    """Get flow metrics."""
    return {
        "event_id": event_id,
        "total_inflow": 156.0,
        "total_outflow": 42.0,
        "net_flow": 114.0,
        "average_velocity": 1.25,
    }
