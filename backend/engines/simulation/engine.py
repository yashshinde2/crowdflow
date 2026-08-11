"""Main simulation engine orchestrating agent movement."""

import random
from typing import Dict, List, Optional, Tuple
from engines.venue.graph import VenueGraph, EdgeData, NodeData
from engines.agents.agent import Agent, BehaviorProfile, AgentState
from engines.simulation.state import SimulationState, EdgeState, ZoneState
from engines.crowd.metrics import (
    calculate_edge_density,
    calculate_zone_density,
    calculate_congestion_factor,
    classify_density,
)
from engines.risk.bottleneck import Bottleneck, detect_bottleneck_at_edge, detect_bottleneck_at_zone


class SimulationEngine:
    """Main simulation engine."""

    def __init__(
        self,
        state: SimulationState,
        venue_graph: VenueGraph,
        timestep: float = 0.5,
        seed: Optional[int] = None,
    ):
        """Initialize simulation engine."""
        self.state = state
        self.venue = venue_graph
        self.timestep = timestep
        
        if seed is not None:
            random.seed(seed)
        
        self.density_thresholds = {
            "low": 1.5,
            "moderate": 2.5,
            "high": 4.0,
            "critical": 5.0,
        }
        
        self.previous_edge_velocities: Dict[str, float] = {}

    def step(self) -> None:
        """Execute one simulation timestep."""
        if self.state.paused or not self.state.simulation_running:
            return
        
        # 1. Move agents
        self._move_agents()
        
        # 2. Calculate metrics
        self._calculate_density_and_flow()
        
        # 3. Update agent states
        self._update_agent_states()
        
        # 4. Spawn new agents if needed
        self._spawn_agents()
        
        # 5. Record metrics for analytics
        self._record_metrics()
        
        # Advance time
        self.state.advance_time()

    def _move_agents(self) -> None:
        """Move agents along their routes."""
        for agent in self.state.get_active_agents():
            if not agent.active or agent.is_at_destination():
                continue
            
            if not agent.route:
                # Need a route
                self._calculate_agent_route(agent)
                if not agent.route:
                    agent.state = AgentState.EXITED
                    agent.active = False
                    self.state.total_agents_exited += 1
                    continue
            
            # Get current edge
            current_node = agent.current_node
            if agent.route_index >= len(agent.route):
                # Reached destination
                agent.state = AgentState.AT_DESTINATION
                agent.active = False
                self.state.total_agents_exited += 1
                continue
            
            next_node = agent.route[agent.route_index]
            edge = self.venue.get_edge(current_node, next_node)
            
            if not edge:
                # Invalid edge, recalculate
                self._calculate_agent_route(agent)
                continue
            
            # Calculate movement distance
            distance_per_step = agent.speed * self.timestep
            max_distance = edge.length
            
            # Move along edge
            agent.position += (distance_per_step / max_distance)
            agent.distance_traveled += distance_per_step
            agent.current_edge = edge.id
            
            # Check if reached next node
            if agent.position >= 1.0:
                agent.position = 0.0
                agent.route_index += 1
                agent.current_node = next_node
                agent.current_edge = None
                
                if agent.route_index >= len(agent.route):
                    agent.state = AgentState.AT_DESTINATION
                    agent.active = False
                    self.state.total_agents_exited += 1

    def _calculate_agent_route(self, agent: Agent) -> None:
        """Calculate route for agent using graph pathfinding."""
        path = self.venue.find_path(agent.current_node, agent.destination)
        if path:
            agent.route = path
            agent.route_index = 0
            agent.state = AgentState.MOVING
        else:
            agent.state = AgentState.EXITED
            agent.active = False
            self.state.total_agents_exited += 1

    def _calculate_density_and_flow(self) -> None:
        """Calculate density and flow metrics for all edges and zones."""
        # Clear previous states
        self.state.edge_states.clear()
        self.state.zone_states.clear()
        
        # Calculate edge metrics
        for edge_id, edge_data in self.venue.edges_dict.items():
            population = self.state.get_population_on_edge(edge_id)
            density = calculate_edge_density(population, edge_data.length, edge_data.width)
            
            # Calculate flow (rough estimate: people reaching the edge per second)
            inflow = population / max(edge_data.base_travel_time, 0.1)
            outflow = max(0, inflow * 0.9)  # Simplified: slightly less outflow
            
            # Average velocity
            avg_velocity = edge_data.length / edge_data.base_travel_time
            
            edge_state = EdgeState(
                edge_id=edge_id,
                population=population,
                density=density,
                flow_rate=inflow,
                average_velocity=avg_velocity,
                risk_score=0.0,
            )
            self.state.edge_states[edge_id] = edge_state
            
            # Store velocity history
            self.previous_edge_velocities[edge_id] = avg_velocity
        
        # Calculate zone metrics (placeholder - expand with actual zone tracking)
        for zone_id in self.state.zone_states:
            zone_state = self.state.zone_states[zone_id]
            zone_state.inflow = zone_state.population / 10.0  # Placeholder
            zone_state.outflow = zone_state.population / 15.0

    def _update_agent_states(self) -> None:
        """Update agent states based on conditions."""
        for agent in self.state.get_active_agents():
            if agent.is_at_destination():
                agent.state = AgentState.AT_DESTINATION
            else:
                agent.state = AgentState.MOVING
            
            # Update speed based on congestion
            if agent.current_edge:
                edge_state = self.state.edge_states.get(agent.current_edge)
                if edge_state:
                    # Get corresponding edge data
                    edge_data = self.venue.get_edge_by_id(agent.current_edge)
                    if edge_data:
                        congestion_factor = calculate_congestion_factor(
                            edge_state.density,
                            edge_data.capacity,
                        )
                        agent.update_speed(congestion_factor)

    def _spawn_agents(self) -> None:
        """Spawn new agents at gates."""
        # This is called by external event scheduling system
        pass

    def _record_metrics(self) -> None:
        """Record metrics for analytics."""
        # Sample zones for recording
        for zone_id, zone_state in self.state.zone_states.items():
            if self.state.current_time % 5.0 < self.timestep:  # Record every 5 seconds
                self.state.record_density_history(
                    zone_id,
                    zone_state.density,
                    zone_state.population,
                )

    def detect_bottlenecks(self) -> List[Bottleneck]:
        """Detect current bottlenecks."""
        bottlenecks: List[Bottleneck] = []
        
        # Check edges
        for edge_id, edge_state in self.state.edge_states.items():
            edge_data = self.venue.get_edge_by_id(edge_id)
            if not edge_data:
                continue
            
            previous_velocity = self.previous_edge_velocities.get(edge_id, edge_state.average_velocity)
            
            bottleneck = detect_bottleneck_at_edge(
                edge_id=edge_id,
                edge_name=edge_id,
                population=edge_state.population,
                density=edge_state.density,
                capacity=edge_data.capacity,
                inflow=edge_state.flow_rate,
                outflow=edge_state.flow_rate * 0.9,
                accumulation_rate=0.0,  # TODO: calculate from history
                average_velocity=edge_state.average_velocity,
                previous_velocity=previous_velocity,
                timestamp=self.state.current_time,
            )
            
            if bottleneck:
                bottlenecks.append(bottleneck)
                self.state.record_bottleneck_history(
                    {
                        "location": edge_id,
                        "severity": bottleneck.severity.value,
                        "risk_score": bottleneck.risk_score,
                    }
                )
        
        return bottlenecks

    def spawn_agents_at_gate(
        self,
        gate_id: str,
        count: int,
        destination_id: str,
        behavior: BehaviorProfile = BehaviorProfile.NORMAL,
    ) -> List[str]:
        """Spawn agents at a gate."""
        agent_ids = []
        
        for _ in range(count):
            agent = Agent(
                current_node=gate_id,
                destination=destination_id,
                behavior=behavior,
                preferred_speed=self._get_speed_for_behavior(behavior),
            )
            
            self.state.add_agent(agent)
            agent_ids.append(agent.id)
            
            # Calculate initial route
            self._calculate_agent_route(agent)
        
        return agent_ids

    def _get_speed_for_behavior(self, behavior: BehaviorProfile) -> float:
        """Get preferred speed for behavior profile."""
        speeds = {
            BehaviorProfile.NORMAL: 1.3,
            BehaviorProfile.FAST: 1.6,
            BehaviorProfile.SLOW: 0.8,
            BehaviorProfile.CROWD_AVERSE: 1.1,
            BehaviorProfile.GROUP: 1.2,
        }
        return speeds.get(behavior, 1.3)
