"""Crowd density and flow calculations."""

from typing import Dict, Tuple
from dataclasses import dataclass
from enum import Enum


class DensityLevel(str, Enum):
    """Crowd density classification."""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class DensityMetrics:
    """Density metrics for a location."""
    location_id: str
    population: int
    area: float
    density: float  # people per m²
    level: DensityLevel
    capacity: int
    utilization: float  # percentage


def classify_density(density: float, thresholds: Dict[str, float]) -> DensityLevel:
    """Classify density level."""
    if density >= thresholds.get("critical", 5.0):
        return DensityLevel.CRITICAL
    elif density >= thresholds.get("high", 4.0):
        return DensityLevel.HIGH
    elif density >= thresholds.get("moderate", 2.5):
        return DensityLevel.MODERATE
    else:
        return DensityLevel.LOW


def calculate_edge_density(
    population: int,
    length: float,
    width: float,
) -> float:
    """Calculate density on an edge."""
    area = length * width
    if area <= 0:
        return 0.0
    return population / area


def calculate_zone_density(
    population: int,
    area: float,
) -> float:
    """Calculate density in a zone."""
    if area <= 0:
        return 0.0
    return population / area


@dataclass
class FlowMetrics:
    """Flow metrics for a location."""
    location_id: str
    inflow: float  # people per second
    outflow: float
    net_flow: float
    accumulation_rate: float  # rate of change
    average_velocity: float  # m/s


def calculate_net_flow(inflow: float, outflow: float) -> float:
    """Calculate net flow (inflow - outflow)."""
    return inflow - outflow


def calculate_accumulation_rate(
    current_population: int,
    previous_population: int,
    timestep: float,
) -> float:
    """Calculate rate of population change."""
    if timestep <= 0:
        return 0.0
    return (current_population - previous_population) / timestep


def calculate_average_velocity(
    distances: list,
    times: list,
) -> float:
    """Calculate average velocity from distance/time samples."""
    if not distances or not times:
        return 1.3
    total_distance = sum(distances)
    total_time = sum(times)
    if total_time <= 0:
        return 1.3
    return total_distance / total_time


def calculate_congestion_factor(density: float, capacity: float) -> float:
    """Calculate speed reduction factor due to congestion.
    
    Returns:
        float: Speed multiplier (1.0 = no congestion, 0.1 = critical congestion)
    """
    utilization = density / capacity if capacity > 0 else 0
    
    # Linear speed reduction based on utilization
    # 0% util → 1.0x speed
    # 100% util → 0.1x speed
    congestion = max(0.0, min(1.0, utilization))
    speed_factor = 1.0 - (congestion * 0.9)  # Can go down to 0.1x speed
    
    return max(0.1, speed_factor)
