"""Optimization engine for scenario comparison and intervention analysis."""

from typing import List, Dict, Optional
from dataclasses import dataclass
from copy import deepcopy

from engines.simulation.engine import SimulationEngine
from engines.simulation.state import SimulationState


@dataclass
class ScenarioResult:
    """Result of scenario simulation."""
    scenario_name: str
    description: str
    
    # Metrics
    peak_population: int
    peak_density: float
    average_density: float
    average_travel_time: float
    evacuation_time: float
    
    # Risk
    critical_zones: int
    total_risk_score: float
    max_bottleneck_risk: float
    
    # Comparison to baseline
    improvement_percentage: float  # How much better than baseline


class OptimizationEngine:
    """Evaluates intervention scenarios and recommends actions."""

    def __init__(self, simulation_engine: SimulationEngine):
        """Initialize optimization engine."""
        self.simulation = simulation_engine
        self.baseline_result = None

    def simulate_scenario(
        self,
        scenario_name: str,
        intervention_fn,
        horizon_minutes: int = 15,
    ) -> ScenarioResult:
        """Simulate a scenario with intervention."""
        
        # Clone state
        test_state = self.simulation.state.clone()
        test_sim = SimulationEngine(
            test_state,
            self.simulation.venue,
            self.simulation.timestep,
        )
        
        # Apply intervention
        intervention_fn(test_sim)
        
        # Run simulation
        steps = int((horizon_minutes * 60) / self.simulation.timestep)
        for _ in range(steps):
            test_sim.step()
        
        # Calculate metrics
        result = self._calculate_scenario_metrics(scenario_name, test_state)
        
        return result

    def compare_scenarios(
        self,
        scenarios: Dict[str, callable],
        horizon_minutes: int = 15,
    ) -> List[ScenarioResult]:
        """Compare multiple scenarios."""
        results = []
        
        for scenario_name, intervention_fn in scenarios.items():
            result = self.simulate_scenario(
                scenario_name,
                intervention_fn,
                horizon_minutes,
            )
            results.append(result)
        
        # Calculate baseline if not set
        if not self.baseline_result:
            self.baseline_result = results[0] if results else None
        
        # Calculate improvements
        for result in results:
            if self.baseline_result:
                improvement = (
                    (self.baseline_result.max_bottleneck_risk - result.max_bottleneck_risk) /
                    max(self.baseline_result.max_bottleneck_risk, 0.1)
                ) * 100
                result.improvement_percentage = max(0, improvement)
        
        return sorted(results, key=lambda r: r.improvement_percentage, reverse=True)

    def _calculate_scenario_metrics(
        self,
        scenario_name: str,
        state: SimulationState,
    ) -> ScenarioResult:
        """Calculate metrics for a scenario."""
        
        # Find peak density
        peak_density = 0.0
        critical_zones = 0
        total_risk = 0.0
        max_risk = 0.0
        
        for zone_state in state.zone_states.values():
            peak_density = max(peak_density, zone_state.density)
            if zone_state.density >= 4.0:
                critical_zones += 1
            total_risk += zone_state.risk_score
            max_risk = max(max_risk, zone_state.risk_score)
        
        # Average metrics
        avg_density = sum(z.density for z in state.zone_states.values()) / max(len(state.zone_states), 1)
        avg_travel_time = 300.0  # Placeholder
        
        return ScenarioResult(
            scenario_name=scenario_name,
            description=f"Scenario: {scenario_name}",
            peak_population=len(state.get_active_agents()),
            peak_density=peak_density,
            average_density=avg_density,
            average_travel_time=avg_travel_time,
            evacuation_time=0.0,  # Placeholder
            critical_zones=critical_zones,
            total_risk_score=total_risk,
            max_bottleneck_risk=max_risk,
            improvement_percentage=0.0,
        )
