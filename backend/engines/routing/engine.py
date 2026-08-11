"""Routing and path optimization."""

from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

from engines.venue.graph import VenueGraph


@dataclass
class RouteOption:
    """A route option for navigation."""
    id: str
    path: List[str]  # Node IDs
    distance: float  # meters
    travel_time: float  # seconds
    current_density: float
    max_density: float
    risk_score: float
    safety_score: float  # 0-1, higher is safer
    score: float  # Combined score for sorting
    congestion_penalty: float


class RoutingEngine:
    """Handles pathfinding and route optimization."""

    def __init__(self, venue_graph: VenueGraph):
        """Initialize routing engine."""
        self.venue = venue_graph
        self.cost_weights = {
            "travel_time": 1.0,
            "congestion": 0.3,
            "density": 0.2,
            "risk": 0.15,
            "bottleneck": 0.25,
        }

    def calculate_routes(
        self,
        source: str,
        destination: str,
        count: int = 3,
    ) -> List[RouteOption]:
        """Calculate multiple route options."""
        paths = self.venue.find_ksp(source, destination, k=count)
        
        routes = []
        for i, path in enumerate(paths):
            distance = self.venue.get_path_distance(path)
            travel_time = self.venue.get_path_travel_time(path)
            
            # TODO: Calculate density and risk along route from simulation state
            
            route = RouteOption(
                id=f"route_{source}_{destination}_{i}",
                path=path,
                distance=distance,
                travel_time=travel_time,
                current_density=1.5,  # Placeholder
                max_density=1.5,  # Placeholder
                risk_score=0.0,  # Placeholder
                safety_score=0.9,
                score=travel_time,
                congestion_penalty=0.0,
            )
            routes.append(route)
        
        return routes

    def get_recommended_route(
        self,
        source: str,
        destination: str,
        objective: str = "balanced",
    ) -> Optional[RouteOption]:
        """Get best route for given objective."""
        routes = self.calculate_routes(source, destination, count=5)
        
        if not routes:
            return None
        
        # Score routes based on objective
        if objective == "fastest":
            return min(routes, key=lambda r: r.travel_time)
        elif objective == "safest":
            return max(routes, key=lambda r: r.safety_score)
        elif objective == "balanced":
            return min(routes, key=lambda r: r.travel_time * 0.7 + (1 - r.safety_score) * 0.3)
        else:
            return routes[0]

    def set_cost_weights(self, weights: Dict[str, float]) -> None:
        """Configure route cost weights."""
        self.cost_weights.update(weights)
