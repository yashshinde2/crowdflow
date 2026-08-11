"""Bottleneck detection from simulation state."""

from dataclasses import dataclass
from typing import List, Optional
from enum import Enum


class BottleneckSeverity(str, Enum):
    """Bottleneck severity level."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


@dataclass
class Bottleneck:
    """Detected bottleneck."""
    id: str
    location_id: str
    location_name: str
    location_type: str  # node, edge, zone
    
    current_density: float
    capacity: float
    population: int
    
    inflow: float
    outflow: float
    accumulation_rate: float
    
    severity: BottleneckSeverity
    risk_score: float  # 0.0 to 1.0
    
    probability: float  # 0.0 to 1.0
    confidence: float  # 0.0 to 1.0
    
    time_to_critical_seconds: Optional[float]  # Projected time to critical state
    
    reasons: List[str]  # Why bottleneck was detected
    
    timestamp: float  # When detected


def detect_bottleneck_at_edge(
    edge_id: str,
    edge_name: str,
    population: int,
    density: float,
    capacity: float,
    inflow: float,
    outflow: float,
    accumulation_rate: float,
    average_velocity: float,
    previous_velocity: float,
    timestamp: float,
) -> Optional[Bottleneck]:
    """Detect bottleneck at an edge."""
    
    reasons = []
    risk_score = 0.0
    
    # Check capacity utilization
    utilization = population / capacity if capacity > 0 else 0
    if utilization > 0.8:
        reasons.append("Capacity utilization > 80%")
        risk_score += 0.2
    
    # Check if inflow > outflow (accumulating crowd)
    if inflow > outflow and accumulation_rate > 0:
        reasons.append("Inflow exceeds outflow - crowd accumulating")
        risk_score += 0.3
    
    # Check density levels
    if density >= 4.0:
        reasons.append("Density critical (> 4.0 people/m²)")
        risk_score += 0.4
        severity = BottleneckSeverity.CRITICAL
    elif density >= 2.5:
        reasons.append("Density elevated (> 2.5 people/m²)")
        risk_score += 0.2
        severity = BottleneckSeverity.HIGH
    else:
        severity = BottleneckSeverity.MEDIUM
    
    # Check velocity trend (decreasing velocity indicates congestion)
    if average_velocity < previous_velocity * 0.8:
        reasons.append("Velocity decreasing - congestion forming")
        risk_score += 0.15
    
    # Only report if risk score is significant
    if risk_score < 0.3:
        return None
    
    # Calculate time to critical (linear projection)
    time_to_critical = None
    if accumulation_rate > 0 and density < 5.0:
        people_needed = (5.0 * (edge_name or "edge") * 10) - population  # Rough estimate
        if people_needed > 0:
            time_to_critical = people_needed / (inflow - outflow)
    
    # Probability based on risk score and trend
    probability = min(0.99, risk_score)
    
    return Bottleneck(
        id=f"bn_{edge_id}",
        location_id=edge_id,
        location_name=edge_name or edge_id,
        location_type="edge",
        current_density=density,
        capacity=capacity,
        population=population,
        inflow=inflow,
        outflow=outflow,
        accumulation_rate=accumulation_rate,
        severity=severity,
        risk_score=min(1.0, risk_score),
        probability=probability,
        confidence=min(1.0, 0.7 + (risk_score * 0.3)),
        time_to_critical_seconds=time_to_critical,
        reasons=reasons,
        timestamp=timestamp,
    )


def detect_bottleneck_at_zone(
    zone_id: str,
    zone_name: str,
    population: int,
    density: float,
    capacity: float,
    inflow: float,
    outflow: float,
    accumulation_rate: float,
    timestamp: float,
) -> Optional[Bottleneck]:
    """Detect bottleneck in a zone."""
    
    reasons = []
    risk_score = 0.0
    
    # Check capacity
    utilization = population / capacity if capacity > 0 else 0
    if utilization > 0.9:
        reasons.append("Capacity utilization > 90%")
        risk_score += 0.25
    
    # Check accumulation
    if inflow > outflow and accumulation_rate > 0:
        reasons.append("Crowd accumulating - inflow exceeds outflow")
        risk_score += 0.35
    
    # Check density
    if density >= 5.0:
        reasons.append("Critical density (> 5.0 people/m²)")
        risk_score += 0.4
        severity = BottleneckSeverity.CRITICAL
    elif density >= 4.0:
        reasons.append("High density (> 4.0 people/m²)")
        risk_score += 0.3
        severity = BottleneckSeverity.HIGH
    elif density >= 2.5:
        severity = BottleneckSeverity.MEDIUM
    else:
        severity = BottleneckSeverity.LOW
    
    if risk_score < 0.3:
        return None
    
    # Time to critical
    time_to_critical = None
    if accumulation_rate > 0 and density < 5.0:
        people_needed = (5.0 * capacity) - population
        if people_needed > 0:
            time_to_critical = people_needed / (inflow - outflow) if (inflow - outflow) > 0 else None
    
    return Bottleneck(
        id=f"bn_{zone_id}",
        location_id=zone_id,
        location_name=zone_name or zone_id,
        location_type="zone",
        current_density=density,
        capacity=capacity,
        population=population,
        inflow=inflow,
        outflow=outflow,
        accumulation_rate=accumulation_rate,
        severity=severity,
        risk_score=min(1.0, risk_score),
        probability=min(0.99, risk_score),
        confidence=min(1.0, 0.7 + (risk_score * 0.3)),
        time_to_critical_seconds=time_to_critical,
        reasons=reasons,
        timestamp=timestamp,
    )
