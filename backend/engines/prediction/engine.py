"""Prediction engine using forward simulation."""

from typing import List, Dict, Optional
from dataclasses import dataclass
from copy import deepcopy

from engines.simulation.state import SimulationState
from engines.simulation.engine import SimulationEngine
from engines.risk.bottleneck import Bottleneck


@dataclass
class Prediction:
    """Future state prediction."""
    horizon_minutes: int
    predicted_time: float
    population: int
    density: float
    predicted_bottlenecks: List[Bottleneck]
    confidence: float
    risk_level: str


class PredictionEngine:
    """Predicts future crowd states using forward simulation."""

    def __init__(self, simulation_engine: SimulationEngine, timestep: float = 0.5):
        """Initialize prediction engine."""
        self.simulation = simulation_engine
        self.timestep = timestep

    def predict(
        self,
        horizon_minutes: int,
        confidence_threshold: float = 0.7,
    ) -> Optional[Prediction]:
        """Predict crowd state at future time."""
        
        # Clone current state
        future_state = self.simulation.state.clone()
        future_simulation = SimulationEngine(
            future_state,
            self.simulation.venue,
            self.timestep,
        )
        
        # Simulate ahead
        steps = int((horizon_minutes * 60) / self.timestep)
        for _ in range(steps):
            future_simulation.step()
        
        # Detect bottlenecks in future state
        bottlenecks = future_simulation.detect_bottlenecks()
        
        # Calculate average metrics
        avg_density = 0.0
        if future_state.zone_states:
            avg_density = sum(z.density for z in future_state.zone_states.values()) / len(future_state.zone_states)
        
        # Calculate confidence based on simulation stability
        confidence = self._calculate_confidence(bottlenecks)
        
        # Determine risk level
        if bottlenecks:
            max_risk = max(b.risk_score for b in bottlenecks)
            if max_risk >= 0.7:
                risk_level = "critical"
            elif max_risk >= 0.5:
                risk_level = "high"
            elif max_risk >= 0.3:
                risk_level = "medium"
            else:
                risk_level = "low"
        else:
            risk_level = "low"
        
        return Prediction(
            horizon_minutes=horizon_minutes,
            predicted_time=future_state.current_time,
            population=len(future_state.get_active_agents()),
            density=avg_density,
            predicted_bottlenecks=bottlenecks,
            confidence=confidence,
            risk_level=risk_level,
        )

    def predict_multiple_horizons(
        self,
        horizons: List[int] = [5, 10, 15],
    ) -> List[Prediction]:
        """Predict at multiple time horizons."""
        predictions = []
        for horizon in horizons:
            pred = self.predict(horizon)
            if pred:
                predictions.append(pred)
        return predictions

    def _calculate_confidence(self, bottlenecks: List[Bottleneck]) -> float:
        """Calculate prediction confidence score."""
        if not bottlenecks:
            return 0.5
        
        # Average bottleneck confidence
        avg_conf = sum(b.confidence for b in bottlenecks) / len(bottlenecks)
        return min(0.95, avg_conf)
