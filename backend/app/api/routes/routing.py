"""Routing API endpoints."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List

router = APIRouter(prefix="/routing", tags=["routing"])


class RouteCalculateRequest(BaseModel):
    """Calculate routes request."""
    source_node: str
    destination_node: str
    objective: str = "balanced"  # fastest, balanced, safest, emergency


@router.post("/calculate")
async def calculate_routes(req: RouteCalculateRequest):
    """Calculate multiple route options."""
    return {
        "routes": [
            {
                "id": "route_1",
                "path": ["node_1", "node_2", "node_3"],
                "distance": 450.0,
                "travel_time": 345.0,
                "density": 1.2,
                "risk_score": 0.2,
                "safety_score": 0.85,
            },
            {
                "id": "route_2",
                "path": ["node_1", "node_4", "node_5", "node_3"],
                "distance": 520.0,
                "travel_time": 390.0,
                "density": 1.5,
                "risk_score": 0.15,
                "safety_score": 0.90,
            },
        ]
    }


@router.post("/recommend")
async def recommend_route(req: RouteCalculateRequest):
    """Get recommended route."""
    return {
        "recommended_route": {
            "id": "route_best",
            "path": ["node_1", "node_4", "node_5", "node_3"],
            "distance": 520.0,
            "travel_time": 390.0,
            "density": 1.5,
            "risk_score": 0.15,
            "safety_score": 0.90,
            "reason": "Balanced route with good safety profile",
        }
    }


@router.get("/routes")
async def list_routes():
    """List recent routes."""
    return {"routes": []}
