"""Simulation state management."""

from dataclasses import dataclass, field
from typing import Dict, List
from copy import deepcopy
import time

from engines.agents.agent import Agent, AgentGroup


@dataclass
class EdgeState:
    """Current state of an edge."""
    edge_id: str
    population: int = 0
    density: float = 0.0
    flow_rate: float = 0.0  # people per second
    average_velocity: float = 1.3
    risk_score: float = 0.0


@dataclass
class ZoneState:
    """Current state of a zone."""
    zone_id: str
    population: int = 0
    density: float = 0.0
    inflow: float = 0.0  # people per second
    outflow: float = 0.0
    risk_score: float = 0.0


class SimulationState:
    """Manages simulation state."""

    def __init__(self, event_id: str, venue_id: str, simulation_seed: int = None):
        """Initialize simulation state."""
        self.event_id = event_id
        self.venue_id = venue_id
        self.simulation_seed = simulation_seed
        
        # Time
        self.current_time: float = 0.0
        self.timestep: float = 0.5  # seconds
        self.paused: bool = False
        
        # Agents
        self.agents: Dict[str, Agent] = {}
        self.agent_groups: Dict[str, AgentGroup] = {}
        self.next_agent_spawn_time: float = 0.0
        
        # State tracking
        self.edge_states: Dict[str, EdgeState] = {}
        self.zone_states: Dict[str, ZoneState] = {}
        
        # Metrics
        self.total_agents_spawned: int = 0
        self.total_agents_exited: int = 0
        self.simulation_running: bool = False
        
        # History (for analytics)
        self.density_history: List[Dict] = field(default_factory=list)
        self.bottleneck_history: List[Dict] = field(default_factory=list)

    def add_agent(self, agent: Agent) -> None:
        """Add agent to simulation."""
        self.agents[agent.id] = agent
        self.total_agents_spawned += 1

    def remove_agent(self, agent_id: str) -> None:
        """Remove agent from simulation."""
        if agent_id in self.agents:
            del self.agents[agent_id]

    def get_agent(self, agent_id: str) -> Agent:
        """Get agent by ID."""
        return self.agents.get(agent_id)

    def add_group(self, group: AgentGroup) -> None:
        """Add agent group."""
        self.agent_groups[group.id] = group

    def get_active_agents(self) -> List[Agent]:
        """Get all active agents."""
        return [a for a in self.agents.values() if a.active]

    def advance_time(self, steps: int = 1) -> None:
        """Advance simulation time."""
        self.current_time += self.timestep * steps

    def get_population_at_node(self, node_id: str) -> int:
        """Get number of agents at a node."""
        return sum(1 for a in self.agents.values() if a.current_node == node_id)

    def get_population_on_edge(self, edge_id: str) -> int:
        """Get number of agents on an edge."""
        return sum(1 for a in self.agents.values() if a.current_edge == edge_id)

    def record_density_history(self, zone_id: str, density: float, population: int) -> None:
        """Record density for analytics."""
        self.density_history.append({
            "time": self.current_time,
            "zone_id": zone_id,
            "density": density,
            "population": population,
        })

    def record_bottleneck_history(self, bottleneck_data: Dict) -> None:
        """Record bottleneck event."""
        self.bottleneck_history.append({
            "time": self.current_time,
            **bottleneck_data,
        })

    def clone(self) -> "SimulationState":
        """Create a deep copy of state for prediction/what-if."""
        return deepcopy(self)

    def to_dict(self) -> Dict:
        """Export state as dictionary."""
        return {
            "event_id": self.event_id,
            "venue_id": self.venue_id,
            "current_time": self.current_time,
            "simulation_time_seconds": int(self.current_time),
            "total_agents": len(self.agents),
            "active_agents": len(self.get_active_agents()),
            "total_spawned": self.total_agents_spawned,
            "total_exited": self.total_agents_exited,
            "paused": self.paused,
            "running": self.simulation_running,
            "agents": [
                {
                    "id": a.id,
                    "position": a.position,
                    "current_node": a.current_node,
                    "destination": a.destination,
                    "speed": a.speed,
                    "state": a.state.value,
                    "behavior": a.behavior.value,
                }
                for a in self.get_active_agents()
            ],
            "edge_states": {
                eid: {
                    "population": es.population,
                    "density": es.density,
                    "flow_rate": es.flow_rate,
                    "average_velocity": es.average_velocity,
                    "risk_score": es.risk_score,
                }
                for eid, es in self.edge_states.items()
            },
            "zone_states": {
                zid: {
                    "population": zs.population,
                    "density": zs.density,
                    "inflow": zs.inflow,
                    "outflow": zs.outflow,
                    "risk_score": zs.risk_score,
                }
                for zid, zs in self.zone_states.items()
            },
        }
